
# MECHANICAL DESIGN + CAD TOOLCHAIN RESEARCH PACK — *HUMAN ON DISPLAY*

**Prepared for:** Orchestrator (Multi-Agent Integration)  
**Scope:** Parametric CAD toolchain, quiet FDM gearing, passive gear-train architecture, continuous-duty motors, lung bellows/pneumatics, shallow-depth eye mechanisms, wall mounting, Bambu Lab A1 Mini manufacturing reality check, and costed Australian BOM.  
**Date of Price & Evidence Verification:** 2026-12-16  

---

## Executive Summary & Key Architectural Decisions

To deliver a quiet, continuous-duty, ~60-gear biomechanical wall installation (914 × 610 × ~90 mm) on a **Bambu Lab A1 Mini** (180 × 180 × 180 mm, no AMS) within a lean **A$200–350 total project budget**, mechanical reliability depends on four disciplined compromises:

1. **Primary CAD Toolchain:** **OpenSCAD (development snapshot with Manifold geometry backend) + BOSL2 (`gears.scad`)**. It is natively scriptable and headless on Linux, generates true involute spur/helical/herringbone gears and 3D-printable asymmetric worm drives, automatically handles pinion profile-shifting, and provides `attach_gear()` to chain meshing gears without manual centre-distance errors.
2. **Gear Train Topology:** Never build a single 60-gear serial chain (friction compounds multiplicatively and will stall). Split the field into **3 parallel branched sub-trains** (max 5–8 meshing hops from each drive motor, ~12–15 active gears per motor) plus **~15–20 static flesh-jammed gears** (zero torque cost). Use **module 1.5–2.0 mm herringbone gears**, **0.15 mm backlash**, **Super Lube PTFE synthetic grease** (or silicone spray on a tight budget), and **tiled printed bearing carrier plates** to lock centre distances to the A1 Mini's XY precision rather than hand-drilled MDF.
3. **Motor Strategy:** Use **3× 28BYJ-48 (5V) geared steppers** (brushless-equivalent stator life, quiet at 4–10 RPM, A$4.52/unit in a 5-pack) for the three light passive gear sub-trains + 1× for the staged heart-escapement tick, and **1× 12V 37 mm metal gearmotor (Altronics J0064, A$29.95)** under-volted via PWM (5–8V) for the higher-torque **lung crank/bellows drive**.
4. **Budget Warning (Critical for Orchestrator):** A full "no-compromise" mechanical BOM with local AU retail servos, 50 ball bearings, brass standoffs, 4 kg of filament, and Super Lube totals **A$438.65**—exceeding the entire A$200–350 artwork budget before electronics, frame, or silicone. Section 9 provides both the **Standard AU Retail BOM (A$438.65)** and a **Lean Budget-Trimmed Mechanical Path (~A$195–245)** so the Orchestrator can stay inside A$350 overall.

---

## 1. CAD Toolchain for Parametric Printable Gears

### Requirements
- Runs natively on **Linux**, ideally **scriptable and headless** (CLI batch export of ~60 unique meshing gears + carrier plates to STL/3MF).
- Produces mathematically accurate **involute** tooth profiles with **herringbone (double-helical)** support, **backlash control**, **profile shifting** for small pinions (<17 teeth), and **worm drives**.
- Generates deterministic **centre distances** so printed bearing plates and MDF drill templates match the gears without hand-tuning.

### Candidate Comparison

| Criterion | OpenSCAD + BOSL2 (`gears.scad`) | FreeCAD + FCGear Workbench | CadQuery / build123d + `py_gearworks` (`gggears`) | Blender Geometry Nodes |
|---|---|---|---|---|
| **Linux Headless CLI** | Native (`openscad -o out.3mf script.scad`); fast with Manifold backend | Possible (`FreeCADCmd` Python scripts), but heavy runtime and brittle API | Native Python (`pip install build123d py-gearworks`), clean CI/headless | Possible (`blender --background --python`), awkward for CAD |
| **True Involute Profiles** | Yes — exact involute with automatic profile shift on small pinions | Yes — `FCGear_InvoluteGear`, full DIN parameters | Yes — exact B-rep involute (`SpurGear`, `HelicalGear`, `BevelGear`) | No native verified involute standard; relies on ad-hoc node math |
| **Herringbone Support** | Built-in (`herringbone=true` in `spur_gear()`) | Built-in (`double_helix=True` in `FCGear_InvoluteGear`) | Manual (stack two opposite `HelicalGear` halves); no single flag | Manual mesh mirroring; prone to non-manifold edges |
| **Worm Drive Support** | Built-in (`worm()` + `worm_gear()`, including asymmetric 3D-printable teeth) | Built-in (`FCGear_WormGear`) | Not yet in core `py_gearworks` feature table | None |
| **Auto-Meshing / Chain Layout** | Built-in `attach_gear()` automatically spaces and phases teeth | Manual centre-distance math in Python | `mesh_to()` helper (docs explicitly note backlash/positioning is WIP) | Manual |
| **Output Format** | Mesh (STL / 3MF) — ideal for FDM slicers | B-rep (STEP) + STL/3MF | B-rep (STEP) + STL/3MF | Mesh (STL/OBJ) — frequent manifold cleanup needed |
| **2024–2025 Community Consensus** | Dominant for code-first FDM printable gears & print-in-place assemblies | Preferred for GUI mechanical CAD (FreeCAD 1.0+ praised), less for headless gear batches | Rising favourite among software engineers needing real B-rep fillets/STEP | Used for organic sculpts/animation, not functional meshing gearboxes |

### Evidence & Community Consensus (2024–2025)
- **BOSL2 (`github.com/BelfrySCAD/BOSL2/wiki/gears.scad`)** is the de facto standard for scriptable FDM gears. Hackaday (Feb 2025) highlighted BOSL2's gear, hinge, and attachment system, while noting that running the **OpenSCAD development/git snapshot with the Manifold backend** eliminates OpenSCAD's historic CGAL rendering slowness on complex herringbone meshes.
- **Profile-shift gotcha (verified via `Altern92/openscad-cad-skills`):** BOSL2 automatically profile-shifts small pinions (<17 teeth at 20° pressure angle) to prevent undercut. That shifts the true meshing centre distance slightly beyond the textbook \( \frac{m}{2}(z_1 + z_2) \) formula (e.g. 38.845 mm vs 38.50 mm, which jams if ignored). Using BOSL2's `gear_dist()` function or `attach_gear()` automatically accounts for profile shift and eliminates binding.
- **CadQuery / build123d + `py_gearworks` (`github.com/GarryBGoode/gggears`)**: Strong Python B-rep alternative (and `MrBunsy/3DPrintedClocks` proves CadQuery works well for 3D-printed clock escapements), but `py_gearworks` documentation explicitly warns that *"Positioning and backlash design is a bit of work-in-progress"*. For 60 meshing gears with worms and custom herringbone profiles, BOSL2 is far more battle-tested.
- **FreeCAD 1.0 + FCGear (`FCGear_InvoluteGear`)**: Produces excellent B-rep double-helical gears, and is worth keeping as a secondary GUI tool for inspecting assemblies or exporting STEP files, but scripting 60-gear multi-plane layouts headlessly in `FreeCADCmd` is significantly clunkier than OpenSCAD + BOSL2.
- **Blender Geometry Nodes**: Rejected for functional gears. While great for organic flesh/membrane sculpts or visual mockups, it lacks engineering-grade involute/profile-shift/backlash verification and risks non-manifold STL exports.

### Primary Recommendation & Starter Workflow
**Use OpenSCAD (Nightly/AppImage with `--backend=Manifold`) + BOSL2 (`gears.scad`)** for all ~60 gears, worms, racks, bearing carrier plates, and 1:1 MDF drill templates.

```openscad
include <BOSL2/std.scad>
include <BOSL2/gears.scad>

// Example: Meshing herringbone pair with FDM-safe backlash & auto-spacing
mod = 1.75;       // Sweet spot for 0.4 mm nozzle
pa  = 20;         // Pressure angle (deg)
ha  = 25;         // Helix angle (deg) - quiet, printable without overhangs
bl  = 0.15;       // FDM backlash (mm)

// Parent driver gear (20T, 608ZZ bearing bore = 22.15 mm)
spur_gear(mod=mod, teeth=20, thickness=8, pressure_angle=pa,
          helical=ha, herringbone=true, backlash=bl, shaft_diam=22.15)
    // Automatically computes exact centre distance (including any profile shift)
    // and flips helix sign to mesh cleanly:
    attach_gear(teeth=34, thickness=8, backlash=bl, shaft_diam=22.15, angle=30);
```

Export headlessly on Linux:
```bash
openscad --backend=Manifold -o plate_01.3mf gear_train.scad
```

---

## 2. Quiet Printed Gearing

Quiet operation is a hard design requirement for *Human on Display* (no speakers; mechanical sound must read as eerie, restrained, and organic rather than rattling plastic toys).

### Tooth Geometry: Spur vs Helical vs Herringbone
- **Spur gears (straight teeth):** Easiest to print, zero axial thrust, **loudest**. Teeth engage instantaneously across the full face width, producing periodic impact clatter and tonal whine at mesh frequency.
- **Helical gears (angled teeth):** Progressive tooth engagement increases contact ratio (2–3 teeth share load simultaneously), noticeably reducing noise and vibration. However, single-helical gears generate **axial thrust** that pushes gears sideways into carrier plates, adding friction and scraping noise unless constrained by thrust bearings.
- **Herringbone / double-helical gears (RECOMMENDED):** Two mirrored helical halves cancel axial thrust completely and **self-centre** on their shafts. Conventional machining struggles to cut herringbones, making FDM 3D printing uniquely suited to them.
  - **Helix angle:** Use **20°–30°** (25° default). Angles >35° create steep tooth-flank overhangs on FDM printers, causing rough undersides that increase noise rather than reduce it.
  - **Assembly note:** Because herringbone gears self-lock axially, meshing gears must be slid onto their parallel shafts simultaneously (or onto removable bearing carrier sub-assemblies). Design shaft retention clips on the front face so any sub-train lifts off as a unit.

### Module Size, Pressure Angle & Tooth Count
- **Module (`m`):** With a standard **0.4 mm nozzle**, module **< 0.8 mm** loses involute curve fidelity and produces rough, noisy teeth. Community guides (BnB3D, Nozzlehub, 3D-Editor) converge on **\( m = 1.5\text{ to }2.0\text{ mm} \)** as the FDM sweet spot: each tooth flank spans 4–6 extrusion lines, tolerates ±0.1 mm print variance, and runs smoothly under light loads.
- **Pressure angle:** **20°** is standard. Increasing to **25°** produces stubbier, stronger teeth that tolerate slightly looser centre distances (useful if hand-drilling MDF, though less necessary if using printed bearing carrier plates).
- **Minimum tooth count:** Avoid **< 17 teeth** at 20° without profile shift (roots undercut and weaken). BOSL2 auto-shifts small pinions; keep minimum pinion size to **12–14 teeth** for smooth rolling.

### Print Orientation & Slicer Settings for Quietness
- **Orientation:** Always print **flat on the build plate (hub up), zero supports**. Layer lines run perpendicular to the shaft axis so tooth flanks shear across layers rather than delaminating along them.
- **Layer height:** **0.12–0.16 mm** for active meshing gears (reduces stair-stepping on helical flanks, directly lowering audible whir). Use 0.20 mm only for static flesh-jammed gears.
- **Walls & infill:** **4 perimeters (1.6 mm wall thickness)** so teeth are 100% solid plastic, with **30–40% gyroid infill** in the gear web.
- **Elephant's foot mitigation:** Add a **0.4 mm × 45° chamfer** on both top and bottom faces of every gear (or enable 0.15 mm elephant-foot compensation in Bambu Studio). Unchamfered bottom layers flare outward and bind at the pitch line.
- **Z-seam placement:** Never leave Z-seams on involute tooth flanks—a 0.1 mm seam blob creates a rhythmic *tick-tick-tick* every revolution. Use **Scarf Joint seams** (available in Bambu Studio / OrcaSlicer) or align seams inside the bore/root valley.

### Backlash Design
Zero-backlash CAD gears **always jam** when FDM-printed due to extrusion swell, corner rounding, and ovality.
- **Recommended CAD backlash:** **0.15 mm** (`backlash=0.15` in BOSL2; practical range 0.10–0.20 mm).
- **Centre-distance clearance:** Print a **2-gear test coupon** on the A1 Mini before committing to 60 gears. If the pair feels snug by hand, increase `backlash` to 0.20 mm or add +0.10 mm to shaft centre distance. A passive gear train driven by a low-torque 28BYJ-48 must spin freely with a light flick of a finger.

### Lubrication Compatible with PLA, PETG & Nearby Silicone
- **Petroleum / mineral oil greases (AVOID):** While technical compatibility data (ECL Lubrication Guide; 3D Printing StackExchange) notes that PLA and PETG are *generally* more resistant to mineral oils than ABS/ASA/polycarbonate (which craze and crack), petroleum greases degrade nearby elastomers, migrate into porous paint/silicone organs, and offer no advantage here.
- **Dry graphite (AVOID):** Sheds black conductive dust that ruins the curated blood/flesh paint finish and risks electronics shorts.
- **Recommended Primary Lubricant:** **Super Lube 21030 Synthetic Multi-Purpose Grease with Syncolon (PTFE)** (NLGI Grade 2, PAO synthetic base + PTFE, dielectric, non-dripping, universally plastic- and elastomer-safe). Verified on Amazon AU at **A$29.38 (90 mL tube)**. A pea-sized smear brushed thinly across meshing teeth lasts years and visibly dampens gear chatter.
- **Budget Alternative:** **CRC 808 Silicone Spray** (Bunnings, **A$13.38**) or pure food-grade silicone grease. Silicone oil is chemically inert to PLA, PETG, and TPU, though a thin spray film dampens noise slightly less than NLGI 2 PTFE grease and requires occasional re-application. *(Caution: keep silicone spray away from any surfaces you plan to paint or glue later—silicone contamination prevents paint adhesion! Apply only after all painting is cured.)*

### Realistic Noise Expectations
- **Expectation:** A well-lubricated, bearing-mounted herringbone PLA+ gear train spinning at **4–15 RPM** produces a soft, low-frequency mechanical purr of roughly **~30–38 dB(A) at 1 m** (comparable to a quiet library or whisper—UNVERIFIED exact dB for this specific layout, estimated from comparable printed clockwork builds).
- **The real noise culprit is NOT the printed gears:** It is **motor gearbox whine** and **acoustic coupling into the 914 × 610 mm MDF backing board**, which acts like a flat-panel loudspeaker.
  - **Mandatory mitigation:** Mount every motor to the rear of the MDF board through **3 mm printed TPU 95A isolation grommets/washers** with no rigid metal screw-to-board contact, and line the rear 30 mm service cavity with cheap acoustic foam or felt offcuts if needed.

---

## 3. Gear Train Architecture for *Human on Display*

### Breaking the 60-Gear Friction Trap
In a serial gear train, each meshing stage loses ~3–8% efficiency (higher for FDM gears). Even at 94% efficiency per stage, a 30-gear serial chain retains only \( 0.94^{30} \approx 15\% \) of input torque—and static stiction from 30 bearings will stall any quiet low-torque motor.

**Recommended Topology: 3 Parallel Branched Sub-Trains + Static Jammed Field**
- **~15–20 Static Jammed Gears (0 motors, 0 bearings):** Clogged solid with silicone adipose flesh, dried/wet blood, and deliberately CAD-stripped teeth. Glued/screwed directly to standoffs. Provides dense visual horror at **zero mechanical load and near-zero hardware cost**.
- **Sub-Train A — Upper/Left "Heart & Escapement" Cluster (~12–15 active gears):** Driven by 1× 28BYJ-48 (or staged sync with escapement). Max **5–6 hops** from the drive pinion via parallel branches (1 drive pinion meshes with 2–3 neighbours simultaneously, each branching outward).
- **Sub-Train B — Centre/Right "Eye & Worm" Cluster (~12–15 active gears):** Driven by 1× 28BYJ-48. Includes the wide-toothed gear rotating slowly across **Eye (b) REV4** and a low-load visual worm drive.
- **Sub-Train C — Lower "Machinery & Cam-Tapper" Cluster (~12–15 active gears):** Driven by 1× 28BYJ-48. Drives a missing-tooth intermittent cluster, a cam-tapper gently poking a flesh membrane, and an optional slow chain run.
- **Dedicated Drive D — Lung Crank / Bellows Mechanism:** Driven independently by **1× 12V metal gearmotor (Altronics J0064)** at 5–8V PWM so breathing cadence is completely decoupled from gear-train speed and can race independently during the *tense* state.

### Three Depth Planes & Centre-Distance Reliability
Hand-drilling 40+ shaft holes into MDF with a beginner hand drill will introduce **±0.5–1.0 mm centre-distance errors**, guaranteeing jammed or skipping gears.
- **Solution — Tiled Printed Bearing Carrier Plates:** In OpenSCAD, divide each active sub-train's base into **modular 4 mm-thick PETG carrier plates** (each ≤ 170 × 170 mm to fit the A1 Mini bed) with integrated bearing bosses/shaft sockets. Bolt these plates to the MDF backing board (only 4 loose-tolerance mounting screws per plate). The A1 Mini's XY precision (±0.05 mm) locks all gear centre distances permanently!
- **Bridging the 3 Depth Planes (~20–30 mm front zone):** Use **compound (stepped) idler gears**—two gears of different diameters printed as one solid piece on a shared shaft—to step motion smoothly between Layer 1 (rear-most front plane, ~5 mm off board), Layer 2 (~14 mm), and Layer 3 (~23 mm). Keep each plane spaced with cut brass tube standoffs (or printed PETG sleeves) over M5 bolts or 8 mm steel rods.

### Intermittent Motion & Horror-Mechanism Tricks
1. **Missing-Tooth (Intermittent) Gears:** In OpenSCAD, subtract 3–5 consecutive teeth from a 24T driver gear. The driven downstream gear turns, abruptly stalls during the gap, then lurches back to life—creating organic "struggling/stalling" behaviour without extra motors.
2. **Printed Slip Clutch (Mandatory Motor Protection):** On each motor output pinion, use a **split-C flexure PETG hub** or a **1 mm-thick TPU 95A friction ring** sandwiched between the shaft hub and gear web. If a gear binds (or a viewer touches an exposed front gear), the clutch slips silently instead of stripping teeth or burning out the motor.
3. **Cam-Tapper Tapping Flesh:** Print a 3-lobe eccentric cam (`10 mm` lift) on a Layer-2 idler shaft; a pivoted PLA lever arm (gravity-returned or light TPU flexure spring) gently taps a translucent silicone adipose pouch every few seconds.
4. **Printable Escapement (Heart-Tick Visual Drive):** True spring-powered FDM clock escapements (e.g. `MrBunsy/3DPrintedClocks` deadbeat anchor escapement: 30–40T escape wheel, 45° pallets) are finicky to balance. Because *Human on Display* explicitly uses **staged, synchronised control**, mount a **36-tooth escape wheel (module 2.0 mm)** and an **anchor/ratchet pawl** oscillated by a dedicated **28BYJ-48** (or quiet SG90 servo) in exact sync with the heart pump's beat. Each heartbeat visually rocks the anchor, indexing the escape wheel one tooth with a subtle mechanical *tick*—100% reliable, never stalls, and can switch instantly to metronome-regular during the rare *takeover* state.
5. **Printable Worm Drive:** Use BOSL2's `worm()` and `worm_gear()` with **asymmetric tooth pressure angles (`pressure_angle=[45, 5]`)** so the bottom flank sits at 45° and prints cleanly upright without supports. Print the worm vertically at 0.12 mm layer height, polish lightly with 400-grit sandpaper, and pack with PTFE grease. Because worm drives have high sliding friction (~40–60% efficiency), use it strictly to drive a **single slow, unloaded decorative gear** (e.g. rotating a slow ring around Eye (d)).
6. **Chain Run (Printable vs Bought):**
   - *3D-printed snap-fit chains:* Stretch, bind, and snap under continuous duty—**avoid**.
   - *3D-printed bolt-and-roller chains:* Proven viable at light loads (Hackaday 2021; 2025 independent-roller M3 bolt design using separate printed rollers + PETG links + M3×20 mm screws/locknuts), though tedious to assemble (~40–60 links) and slightly clacky.
   - *Commercial bicycle chain:* Poor fit on printed sprockets unless using exact ANSI #25 / #35 pitch; heavy and oily.
   - **Recommendation:** For a quiet, lean, beginner-safe chain visual, either (a) print a **short (~25-link) PETG independent-roller chain with M3 pins** running very slowly (<5 RPM) with PTFE grease, OR (b) use a **short decorative static/tensioned chain** and put actual motion into a **silent GT2 timing belt** (or the slipped-off belt on the plated-shut Throat!).

### Bearings, Shafts & Standoffs — Verified Australian Hardware

| Component | Spec | Verified AU Price | Supplier & Link | Best Use in Piece |
|---|---|---|---|---|
| **608ZZ Ball Bearings** | 8 mm ID × 22 mm OD × 7 mm W, double-shielded | **A$12.99** (20-pack = A$0.65/ea) | Amazon AU ([QWORK 20-pack](https://www.amazon.com.au/QWORK-bearing-Longboard-skateboards-scooters/dp/B09PVDDBWF)) *(Core Electronics Adafruit 4-pack: A$16.80)* | Primary bearings for medium/large gears (≥20T at m=1.75) |
| **MR105ZZ Micro Bearings** | 5 mm ID × 10 mm OD × 4 mm W, double-shielded | **A$19.99** (10-pack = A$2.00/ea) | Amazon AU ([uxcell 10-pack](https://www.amazon.com.au/dp/B0GWXM9JQF)) | Small pinions (<18T) & compact eye/cam pivots |
| **625ZZ Ball Bearings** | 5 mm ID × 16 mm OD × 5 mm W, double-shielded | **A$28.04** (10-pack = A$2.80/ea) | Amazon AU ([ThsGivingStore 10-pack](https://www.amazon.com.au/Bearings-5x16x5mm-Thickness-Pre-Lubricated-Scooters/dp/B0B4BZJBZW)) | Mid-size M5-shaft gears *(costlier than 608ZZ; prefer 608ZZ + MR105ZZ)* |
| **8 mm Steel Shaft** | 8 mm × 2 m mild steel round rod | **A$9.10** | Bunnings ([Wesfab 8mm × 2m](https://trade.bunnings.com.au/steel-handyman-rod-8mm-2m_p1060986)) | Cut with hacksaw for 608ZZ gear axles *(may need light sanding for slip fit)* |
| **M3/M4/M5 Fasteners** | 510 pc 304 SS button-head screws + nuts | **A$23.99** | Amazon AU ([FullFun 510pc kit](https://www.amazon.com.au/FullFun-Button-Head-Assortment-Stainless/dp/B0CJ3G3XK2)) | M5 bolts double as 5 mm shafts for MR105ZZ; M3/M4 for mounts |
| **Brass Tube Standoffs** | 2/3/4/5/6/7 mm OD × 0.5 mm wall × 300 mm (6-pack) | **A$26.99** | Amazon AU ([uxcell 6-pack](https://www.amazon.com.au/uxcell-Brass-Thickness-Length-Tubing/dp/B0B9422DMV)) | Cut-to-length sleeves over M3–M5 bolts for depth-plane spacing *(optional; PETG spacers save A$27)* |

*Note on bearing bores:* Always design printed bearing pockets **+0.15 mm oversized** (e.g. 22.15 mm for 608ZZ, 10.15 mm for MR105ZZ) and test-print a single gauge block on the A1 Mini for a firm thumb-press fit without cracking the gear hub.

---

## 4. Motor Selection for Continuous Art Installation Duty

An art installation running 4–8 hours/day accumulates **1,500–3,000 hours/year**. Cheap brushed motors fail rapidly if overloaded or run continuously at rated voltage.

### Motor Comparison

| Motor Type | Verified AU Price & Source | Torque & Speed | Continuous Lifespan Evidence | Acoustic Noise | Fit for 30 mm Rear Cavity |
|---|---|---|---|---|---|
| **N20 Micro Metal Gearmotor** (150:1, 6–12V) | **A$17.25** ea — Altronics ([J0054](https://www.altronics.com.au/p/j0054-micro-m20-geared-motor-150:1-50-200rpm/)) | ~2.9 kg·cm stall; 50–200 RPM | **200–500 hours** typical brush life at ≤50% duty cycle (Keshuo N20 datasheet). Poor for continuous art duty. | High-pitched metallic gearbox whine | Fits easily (10 × 12 × 34 mm) |
| **28BYJ-48 Geared Stepper (5V) + ULN2003** | **A$22.59** (5-pack = **A$4.52/ea**) — Amazon AU ([ELEGOO](https://www.amazon.com.au/dp/B0772GMX6J)); **A$6.34/ea** — Little Bird ([SKU](https://littlebirdelectronics.com.au/products/geared-stepper-motor-5v-w-driver)) | ~0.3 kg·cm pull-in; 4–12 RPM (1:64 plastic gears) | **~1,000–2,000 hours** continuous MTBF (no brushes; limited by Oilite sleeve bearings & plastic gears, per Electronics SE). Much longer if coils de-energised during pauses so case stays <30°C. | **Very quiet** at 4–10 RPM (soft hum); audible buzz only if over-driven >12 RPM | Fits easily (**19 mm body depth**, 28 mm Ø) |
| **25 mm DC Metal Gearmotor (JGA25-370 / Pololu 25D)** | **A$31.04** — Amazon AU ([DollaTek 12V 60RPM](https://www.amazon.com.au/DollaTek-JGA25-370-60RPM-Micro-Reduction/dp/B0888CT89C)); Pololu 25D **A$73.70** — Core Electronics | 3–4 kg·cm continuous; 30–60 RPM | **1,000–3,000 hours** brushed DC life (longer when under-volted at 5–8V PWM at <25% stall current). | Moderate spur-gear whine at 12V; **quiet at 5–7V** | Tight if mounted perpendicular (52 mm long); **mount parallel to board** with bevel/worm or offset shaft, or recess into front plane |
| **37 mm DC Metal Gearmotor (Altronics J0064 / Pololu 37D)** | **A$29.95** — Altronics (J0064 12V 66RPM 90:1); Pololu 37D Helical Pinion **A$98.95** — Core Electronics | **17 kg·cm rated** / 35 kg·cm stall (J0064) | **1,500–3,000+ hours** (larger carbon brushes; massive torque headroom means it runs at <10% load). | Moderate at 12V; **very quiet at 5–7V PWM** (Pololu 37D helical first stage is quieter still, but A$99 blows budget) | Body 37 mm Ø — mount **flush on rear cavity cutout** or slightly recessed into front machinery layer (depth ~54–65 mm long, mount parallel or angled) |
| **Brushless DC (BLDC) Gearmotor** | **A$60–120+ ea** (UNVERIFIED AU retail) | High | **5,000–15,000 hours** (bearing-limited, no brushes) | ~10 dB quieter than brushed (45–65 dB vs 55–75 dB) | **Overkill** for A$200–350 budget; adds controller complexity |

### Recommendation: Primary + Fallback
- **Primary Architecture:**
  - **3× 28BYJ-48 (5V + ULN2003)** driving the three light, ball-bearing-mounted passive gear sub-trains (plus **1× 28BYJ-48** for the heart-sync escapement, leaving **1 spare** from the A$22.59 5-pack). Why: **19 mm body depth** drops cleanly inside the 30 mm rear service cavity without cutting structural framing; near-silent at 5–10 RPM; exact speed/direction/freeze control in software (startle-freeze is instantaneous and zero-coast); and A$4.52 drop-in replacement if a gearbox wears out after a year. **Critical firmware rule:** turn off all 4 ULN2003 coil pins (`0,0,0,0`) whenever a sub-train is paused/frozen—holding torque is unnecessary on a 1:64 geared vertical-shaft train, and de-energising keeps the motor cool (<30°C) and silent.
  - **1× Altronics J0064 12V 66RPM 90:1 Metal Gearmotor (A$29.95)** driven via a cheap MOSFET/H-bridge at **5–8V PWM** (~25–40 RPM, geared down 2:1 via printed herringbone gears to **12–20 breaths/min**) to power the **lung bellows/crank**. Why: the lungs require real mechanical work to compress air and flex silicone every 3–5 seconds; a 28BYJ-48 lacks torque here, whereas the J0064 (17 kg·cm rated) loafs at <10% load, staying cool and whisper-quiet when under-volted. *(Note on mounting depth: J0064 is ~55 mm long; mount it **parallel** to the backing board inside the 30 mm rear cavity using a printed 90° bevel gear or crank-rocker linkage, or let its shaft pass forward into the lung-drive housing.)*
- **Fallback:** If a passive gear sub-train exhibits too much drag for a 28BYJ-48, swap that single channel to a **DollaTek JGA25-370 (A$31.04)** or second **Altronics J0064 (A$29.95)** run at 5–7V PWM. Do **not** use N20 micro gearmotors for continuous duty (too noisy, too short-lived), and skip BLDC gearmotors unless the budget triples.

---

## 5. Bellows Design & Lung Inflation Mechanics

### Displacement Calculation (~15 mm Forward Inflation)
Assume each half-relief silicone lung has a front footprint of roughly **140 mm tall × 95 mm wide** (elliptical area \( A = \pi \times 7.0 \times 4.75 \approx 104\text{ cm}^2 \)). When inflated forward by \( h = 15\text{ mm} = 1.5\text{ cm} \) in a dome/paraboloid profile, the swept internal volume is approximately \( 0.5\text{ to }0.6 \times A \times h \):
\[
V_{\text{lung}} \approx 0.55 \times 104\text{ cm}^2 \times 1.5\text{ cm} \approx 85.8\text{ mL}
\]
Accounting for ~15% tubing dead-volume compression at low inflation pressure (~2–5 kPa / 0.02–0.05 bar), each lung requires **~90–110 mL of displaced air per breath**.

**Out-of-phase advantage:** Because the two lungs breathe **out of phase**, driving two bellows (or pistons) **180° opposed on a single crank** balances the elastic spring force of the silicone lungs—one lung deflating assists the crank in inflating the other, halving peak motor torque and eliminating rhythmic motor straining noise!

### Option A: 3D-Printed TPU 95A Accordion Bellows (Primary)
- **Printability on A1 Mini (180 × 180 × 180 mm):** Confirmed viable. The A1 Mini's direct-drive extruder handles TPU 95A cleanly, though volumetric flow is clamped to **~3.6 mm³/s** (~15–43 mm/s effective speed).
- **Geometry for 100 mL displacement:** A cylindrical pleated bellows with **Ø80 mm mean diameter** (area \( \approx 50\text{ cm}^2 \)) needs only **~22–25 mm linear stroke** to displace **110–125 mL**! Compact enough to sit visibly on the front/mid plane as the exposed "replacement diaphragm" (two bellows side-by-side easily fit the A1 Mini bed).
- **Print orientation & overhang rule:** Print **upright (pleat axis along Z)** with **pleat wall angles ≤ 45°** (40°–45°). Bambu Lab forum reports (Sept 2025) specifically document inward-facing TPU bellows overhangs drooping and forming pinholes when printed in single-wall vase mode on a 0.4 mm nozzle.
- **Wall thickness & airtight settings:** Do **not** rely on 0.4 mm vase mode. Use **standard 2-perimeter walls (0.8 mm total wall thickness, 25% overlap)** at **0.12–0.16 mm layer height**, **230–235°C nozzle**, **30–40°C bed**, **15–25 mm/s**, and **part cooling fan reduced to 20–30%** (high fan blows molten TPU strands off overhangs). Dry the TPU spool at 65–70°C before printing.
- **Fatigue life evidence:** A 2024 Springer study (*Int J Adv Manuf Technol*, `10.1007/s00170-024-14216-0`) fatigue-tested FFF-printed TPU bellows to failure and recorded a **mean of 6,410 cycles at 3 bar (300 kPa)**—nearly double cast silicone (3,439 cycles at 1 bar). Our lungs operate at **~0.03 bar (3 kPa)**—roughly **100× lower pressure stress**—meaning a defect-free TPU bellows will comfortably survive **tens to hundreds of thousands of breaths** (months to years of exhibition).
- **Noise:** **Virtually silent**—zero sliding seals, only soft elastomeric flexing.

### Option B: Dual 100 mL Plastic Syringe Piston Pump (Beginner Fallback)
- **Verified AU hardware:** **YOKONICO 100 mL Large Plastic Syringes + 130 cm Tubing (2-pack)** — **A$14.99** on Amazon AU ([B0F2956DJG](https://www.amazon.com.au/Large-Syringe-100ML-Tubing-Measuring/dp/B0F2956DJG)).
- **Pros:** Guaranteed 100 mL airtight displacement out of the box; eliminates buying a A$39 TPU spool and debugging TPU airtightness; looks eerily clinical if mounted visibly on the front as medical pistons (or hidden horizontally in the 30 mm rear cavity).
- **Cons:** Requires ~90–100 mm linear crank/scotch-yoke stroke; rubber plunger seals can develop faint squeaking or stick-slip after thousands of cycles unless lubricated with pure silicone grease (included plungers are removable for re-lubing).

### Option C: Crank-Driven Flat Diaphragm Pump (Shallow-Depth Alternative)
- Clamp a cast silicone or thin TPU sheet between two printed circular flanges (Ø110 mm) with an eccentric crank pushing a central rigid puck ±10 mm (20 mm stroke → ~95 mL).
- **Pros:** Zero sliding friction, silent, ultra-shallow (~22 mm depth), very high fatigue life.
- **Cons:** Requires airtight perimeter gasket clamping (8–12 M3 bolts around flange) and looks less iconic than a pleated accordion bellows.

### Recommendation
- **Primary:** **Printed TPU 95A accordion bellows (Ø80 mm, 25 mm stroke, 0.8 mm 2-wall, 42° pleats)** visibly driven by an exposed herringbone gear + crank linkage (delivers the exact "machine = replacement diaphragm" visual + silent operation).
- **Fallback (and Budget Saver):** If the builder wants to save A$24 (skipping the 1 kg TPU spool) or hits TPU pinhole leaks, drop straight to **2× 100 mL silicone-greased syringes (A$14.99)** driven 180° out of phase by a printed Scotch-yoke or crank-slider mechanism.

---

## 6. Eye Mechanisms in Shallow Depth (~24 mm Eyeballs, ~40 mm Budget)

### Evaluation of 3 Real Open-Source Designs

| Design & Source | Eyeball Size & Servos | Depth & Form Factor | Printability & Hardware | License & Fit for *Human on Display* |
|---|---|---|---|---|
| **1. Will Cogley — EyeMech ε3.2** ([Printables #1220172](https://www.printables.com/model/1220172-animatronic-eye-mechanism-e31), [GitHub](https://github.com/will-cogley/EyeMech_Epsilon), updated Mar 2025) | Dual-eye pair (~24–26 mm); **6× SG90/MG90S** (2 pan/tilt + 4 eyelids) | Coupled dual-eye frame; **~55–65 mm deep** with rear servo block | Print-in-place (ε3.2-PIP) or snap-fit (ε2); beginner-accessible with servo fit test block; delicate support removal | Printables Standard License (non-commercial). **Poor direct fit** because our 5 eyes are spatially scattered and must wander *independently* when idle. Borrow its gimbal/eyelid geometry for Eye (a) only. |
| **2. Kikketer — Moving Single Eye** ([Printables #1351835](https://www.printables.com/model/1351835-moving-single-eye), updated Aug 2025) | Single eye (~24–26 mm, 14 mm cabochon iris); **2× SG90** (pan + tilt) | Ultra-compact minimal box built specifically for a **"wall of eyes"** | Prints easily on A1 Mini; self-tapping screw bosses (6× M2×5, 1× M2.6×10, 4.5 cm wire); author explicitly notes plastic-gear SG90s are quieter | Printables Standard License. **Best match for Eyes (b), (c), (d), and (e)**—independent, tiny footprint, minimal servo count, beginner-friendly. |
| **3. HendrikxWorkshop — Animatronic Eye 26mm** ([Printables #278158](https://www.printables.com/model/278158-animatronic-eye-26mm)) | Single **26 mm** eyeball; **4× SG90/MG90S** (pan, tilt, upper lid, lower lid) | Single-eye housing; **~50–60 mm deep** with rear servos + 1.2 mm pushrods | Straightforward FDM print; uses M2 screws, 1.2 mm steel rod, 4× M2 ball joints | Printables Standard License. **Best reference for Eye (a) Dominant Eye**, modified to relocate servos into the rear cavity. |

### Solving the ~40 mm Shallow-Depth Constraint
A 9g micro servo (SG90/MG90S) measures **22.8 × 12.2 × 28.5 mm** (plus ~8 mm for wires and horn = ~37 mm). Stacking a 24 mm eyeball + gimbal (~28 mm) directly in front of a perpendicular servo (~37 mm) yields **~65 mm**, which breaches a 40 mm front budget—**unless we use the piece's full multi-layer architecture:**
- Mount the **24 mm eyeball + 2-axis gimbal** in the front machinery/organ zone (**~26–30 mm total front depth**).
- Mount the **9g servos flat (sideways) inside the 30 mm rear service cavity** behind the MDF backing board.
- Connect servo horns to the eyeball gimbal via **1.2 mm stiff steel wire pushrods** passing through small 6 × 12 mm slots in the backing board. This keeps front depth ≤ 30 mm, rear depth ≤ 25 mm, hides all servo wiring, and muffles servo buzz behind the MDF board!

### Eyelid Strategy & Per-Eye Servo Budget
Independent upper + lower eyelids normally consume 2 extra servos per eye. To stay quiet, compact, and on budget:
- **Eye (a) Dominant Eye (3 servos):** 2 servos (pan + tilt) + **1 single eyelid servo** driving both upper and lower eyelids symmetrically via opposite ends of a double-sided servo horn (linked blink/squint—saves 1 servo and simplifies code).
- **Eye (b) REV4 Older Cloudy Eye (2 servos):** Pan + tilt (software-quantised lag/jerk); wide-toothed gear rotating in front is driven passively by Sub-Train B.
- **Eye (c) Crossed-Out Stapled Eye (2 servos):** Pan + tilt (aims a fixed 5°–8° off-target in software; stapled cuts painted/glued on static surround).
- **Eye (d) Trapped Eye (2 servos, or 1 servo fallback):** Pan + tilt with software/mechanical end-stops inside surrounding gears.
- **Eye (e) Hidden Peeking Eye (1 servo):** Single servo drives a small swinging/sliding shutter or 1-axis peek-out arm when the room is empty.
- **Total eye servos: 10 micro servos** (plus **1× MG90S** for the heart ribcage tightening cam = **11 servos total**; or 10 if Eye (d) is 1-axis).
- **SG90 vs MG90S:** Plastic-gear **SG90s** (Jaycar YM2758, A$11.95 ea / A$9.45 for 10+) are slightly **quieter** than metal-gear **MG90S** (Amazon AU DaFuRui 5-pack A$45.90; Altronics A$13.95 ea; Core Electronics MG90D A$19.50) and have plenty of torque for a 5 g hollow printed eyeball. Use **MG90S** for the higher-load ribcage clamp and dominant eyelid, and **SG90** (or all-MG90S from a bulk pack) for the eyeballs. **Quietness tip:** disable servo PWM pulses (or detach) during long idle stillness if the eyeball holds position via friction, eliminating analog servo hunting buzz.

---

## 7. Wall Mounting (8–12 kg Kinetic Piece, Brisbane AU)

### Weight Estimate Breakdown
| Subsystem | Estimated Mass |
|---|---|
| Kmart 61 × 91.5 cm MDF poster frame (glass/backing discarded or swapped) | ~2.0–2.5 kg |
| Store-cut 9 mm MDF or 12 mm ply backing board (914 × 610 mm) | ~3.5–4.5 kg |
| Printed PLA+/PETG/TPU parts (~60 gears, carrier plates, depth extension, mounts) | ~2.0–2.5 kg |
| Silicone organs, adipose flesh, resin/paint, closed-loop circulation fluid (~150 mL) | ~1.2–1.8 kg |
| Motors, 10–11 servos, peristaltic pump, bearings, steel shafts, electronics | ~1.2–1.5 kg |
| **Total Estimated Mass** | **~9.9–12.8 kg** |

Design for a **15 kg working load** with a **3× safety factor (45 kg hardware rating)** because continuous low-level vibration can loosen marginal drywall fixings over time.

### Cleat Choice: Aluminium vs Wood vs Printed
- **3D-printed PLA/PETG French cleat: REJECTED.** PLA exhibits significant creep under sustained static shear/cantilever loads, particularly in Brisbane's humid 30–35°C+ summers. A 12 kg wall piece falling is a severe safety hazard.
- **Timber French cleat:** Strong, cheap, but requires angled 45° ripping—violating the **"no woodwork by the builder"** constraint.
- **Recommended — Bunnings Hangman 45KG Heavy Duty Picture & Mirror Hanger ([p0390342](https://www.bunnings.com.au/hangman-45kg-picture-mirror-picture-hanger_p0390342), A$20.96):** Aircraft-grade interlocking aluminium French cleat rated to **45 kg**, includes built-in bubble level, mounting screws, and Walldog anchorless fasteners. Zero woodworking, sits tight to the wall, allows easy lift-off for rear service-cavity maintenance!
- **Plumb & vibration isolation:** Glue two printed **TPU 95A bumper pads** (matching the cleat thickness, ~6 mm) to the bottom-left and bottom-right rear corners of the backing board so the piece hangs perfectly vertical and does not transmit motor vibration into the wall.

### Wall Anchors (Australian Substrates — Beginner-Safe)
1. **Plasterboard / Gyprock over Timber or Steel Studs (Standard AU Wall):**
   - Locate studs (standard AU spacing: **450 mm or 600 mm**; the 914 mm landscape piece will span 1–2 studs). Drive 10G × 50 mm wood screws through the Hangman wall track directly into at least **1 (ideally 2) studs**.
   - For the track holes between studs (10 mm Gyprock hollow cavity), use **Ramset Hollow Wall Anchor Zinc 8–13 mm, 4-Pack** (Bunnings [p1160857](https://www.bunnings.com.au/ramset-hollow-wall-anchor-zinc-8-13mm-4-pack_p1160857), **A$6.96**, rated up to **32 kg**). Its collapsing metal legs clamp behind the plasterboard and resist vibration pull-out far better than plastic screw-in plugs.
   - *Note:* Avoid relying solely on plastic Ramset Wallmate Twist-N-Locks (A$4.20, ~15 kg static) for a 12 kg vibrating piece if no stud is hit.
2. **Solid Brick / Masonry Alternative (Common in older Brisbane homes):**
   - Drill 7 mm masonry holes into **solid brick** (never into mortar joints) and insert **Ramset 7 × 35 mm Green Wall Plugs, 25-Pack** (Bunnings [p2260645](https://www.bunnings.com.au/ramset-7-x-35mm-green-wall-plugs-25-pack_p2260645), **A$2.99**) with 10G × 50 mm screws (4–6 fixings along the Hangman cleat).

---

## 8. Bambu Lab A1 Mini Reality Check

### Specifications & Build-Volume Constraints
- **Build volume:** **180 × 180 × 180 mm** (bedslinger, direct-drive extruder, 0.4 mm nozzle, textured PEI plate, max bed 80°C, open frame, **no AMS**).
- **Tiling strategy:** Every large part must be designed parametrically in OpenSCAD to tile under **170 × 170 mm**:
  - *Matte-black frame depth extension (914 × 610 mm perimeter = 3,048 mm total length):* Split into **20 interlocking dovetail segments** (~150–160 mm each, 35–40 mm deep) glued with CA/epoxy and screwed to the MDF backing board.
  - *Gear bearing carrier plates:* Split into **6–8 modular sub-plates** (≤165 × 165 mm) keyed with alignment pins.

### Realistic Print Time Estimates
- **PLA+ gears & brackets** (0.4 mm nozzle, 0.16 mm layer height, 4 walls, 35% gyroid infill, 60–100 mm/s outer walls → ~6–8 mm³/s average flow): **~30–40 hours per kg** (~25–33 g/hr).
- **Structural PETG** (frame extension segments, carrier plates at 0.20 mm layers): **~22–30 hours per kg**.
- **TPU 95A bellows** (clamped to 3.6 mm³/s max flow, 15–25 mm/s, 0.16 mm layers): **~75–100 hours per kg** (two bellows weigh ~100 g total → **~8–10 hours total**).
- **Full project print budget (~2.0–2.5 kg total):** **~65–95 hours of printer time** (~20–28 build plates, easily completed in 1–2 weeks of evening/overnight runs).

### Material Assignment Matrix

| Material | Verified AU Source & Price | Assigned Parts | Reasoning |
|---|---|---|---|
| **PLA+ (Black)** | eSUN PLA+ 1 kg — **A$26.99** ([Amazon AU](https://www.amazon.com.au/eSUN-Printing-Filament-Dimensional-Accuracy/dp/B094HNX5DT)) | All ~60 gears (active + static), eye gimbals, eyeballs, frame depth extension, "STOP TALKING" plaque, escapement | Highest rigidity, crispest involute teeth, superior wear resistance to PETG at room temp (EngineerDog data), easiest to sand/paint |
| **PETG (Black)** | eSUN HS PETG 1 kg — **A$32.99** ([Amazon AU](https://www.amazon.com.au/dp/B0CLTTKK4L)) | Motor mounting brackets, bearing carrier plates, pipe-highway flange clamps, slip-clutch flexures, standoffs | Higher heat deflection (~70–75°C vs PLA's ~55°C) near warm motors; ductile enough for snap-fit slip clutches & Brisbane summer stability |
| **TPU 95A** | eSUN TPU 95A 1 kg — **A$38.99** ([Amazon AU](https://www.amazon.com.au/eSUN-Printing-Filament-Dimensional-Accuracy/dp/B094HN4M9K)) | Lung bellows (primary), motor vibration-isolation grommets, slip-clutch friction rings, wall bumper pads | Silent elastomeric flexing, acoustic decoupling, high low-pressure fatigue life |

### What Fails Printing Gears on a Bedslinger (A1 Mini) & How to Prevent It
1. **Elephant's foot binding:** Textured PEI squishes layer 1 outward by 0.15–0.25 mm, jamming meshing teeth. **Fix:** 0.4 mm bottom/top chamfer in BOSL2 + 0.15 mm elephant-foot compensation in Bambu Studio.
2. **Z-seam tooth clicking:** Seam blobs on involute flanks cause rhythmic ticking. **Fix:** Enable **Scarf Joint** seams in Bambu Studio or force seams into the root valley.
3. **Batch plate detachment:** Printing 12 small gears at once risks one curling and knocking the rest loose during rapid Y-axis bed moves. **Fix:** Limit plates to **4–6 gears**, wash PEI plate with dish soap + warm water (not just IPA), and cap Y-axis travel acceleration to 4,000–5,000 mm/s² for small parts.
4. **Over-speeding herringbone overhangs:** Default Bambu 200+ mm/s outer walls degrade 25°–30° helical flanks. **Fix:** Cap **outer wall speed to 60–80 mm/s** for active gears.
5. **No AMS (single colour):** Non-issue—and actually a benefit (zero purge waste, faster prints). Print all mechanical parts in solid black PLA+/PETG; all metallic rust, gunmetal dry-brushing, marker revision notes, and matte/gloss blood are applied post-print by hand.

---

## 9. BOM COSTED (Mechanical & Mounting Scope)

> **W26 / R2 Material-Truth Addendum:** See **`docs/REAL_MATERIALS.md`** for the costed AU real-metal & real-rubber upgrades replacing plastic-on-plastic hero parts: bent 6.3 mm mild steel ribcage rods (keeping W15 pivot/servo CAD), real black rubber O-ring for the slipped throat belt (replacing rigid printed `B05`), real steel jack chain (`Pinnacle 2 mm`, A$4.55), blackened M3/M4 socket-head cap screws (replacing stainless button-heads & printed PETG thumbscrews), 2–3 sheet-metal cover plates (`CP-1..CP-3`), and matte-black aluminium perimeter trim.

### A. Standard Verified AU Retail Mechanical BOM

| Item | Spec | Qty | Unit Price (AUD) | Total (AUD) | Supplier | URL | Evidence Date |
|---|---|---:|---:|---:|---|---|---|
| eSUN PLA+ Filament (Black) | 1.75 mm, 1 kg spool (gears, gimbals, frame ext.) | 2 | $26.99 | $53.98 | Amazon AU | https://www.amazon.com.au/eSUN-Printing-Filament-Dimensional-Accuracy/dp/B094HNX5DT | 2026-12-16 |
| eSUN High-Speed PETG (Solid Black) | 1.75 mm, 1 kg spool (motor mounts, carrier plates, clamps) | 1 | $32.99 | $32.99 | Amazon AU | https://www.amazon.com.au/dp/B0CLTTKK4L | 2026-12-16 |
| eSUN TPU 95A Filament (Clear) | 1.75 mm, 1 kg spool (bellows, motor grommets, bumpers) | 1 | $38.99 | $38.99 | Amazon AU | https://www.amazon.com.au/eSUN-Printing-Filament-Dimensional-Accuracy/dp/B094HN4M9K | 2026-12-16 |
| ELEGOO 28BYJ-48 Stepper + ULN2003 (5-Pack) | 5V, 1:64 geared stepper + driver boards (3× sub-trains + 1× escapement + 1× spare) | 1 | $22.59 | $22.59 | Amazon AU | https://www.amazon.com.au/dp/B0772GMX6J | 2026-12-16 |
| Altronics J0064 12V 66RPM Gear Motor | 90:1 metal gearbox, 17 kg·cm rated / 35 kg·cm stall (lung crank drive, run 5–8V PWM) | 1 | $29.95 | $29.95 | Altronics | https://www.altronics.com.au/projects/?brws=2&pg=50&pz=50&srt=9 *(catalog listing; direct `/p/j0064` URL UNVERIFIED)* | 2026-12-16 |
| DaFuRui MG90S 9g Metal Gear Servos (5-Pack) | 4.8–6V, 2.2 kg·cm, 180° (10 servos: 5 eyes + ribcage) | 2 | $45.90 | $91.80 | Amazon AU | https://www.amazon.com.au/DaFuRui-Compatible-Helicopter-Airplane-Controls/dp/B085VLFYZH | 2026-12-16 |
| QWORK 608ZZ Ball Bearings (20-Pack) | 8 × 22 × 7 mm, double-shielded carbon steel (40 pcs total) | 2 | $12.99 | $25.98 | Amazon AU | https://www.amazon.com.au/QWORK-bearing-Longboard-skateboards-scooters/dp/B09PVDDBWF | 2026-12-16 |
| uxcell MR105ZZ Micro Ball Bearings (10-Pack) | 5 × 10 × 4 mm, double-shielded (small pinions/pivots) | 1 | $19.99 | $19.99 | Amazon AU | https://www.amazon.com.au/dp/B0GWXM9JQF | 2026-12-16 |
| Wesfab Steel Handyman Rod | 8 mm Ø × 2 m mild steel round bar (608ZZ shafts) | 1 | $9.10 | $9.10 | Bunnings | https://trade.bunnings.com.au/steel-handyman-rod-8mm-2m_p1060986 | 2026-12-16 |
| uxcell Brass Round Tube Assortment (6-Pack) | 2–7 mm OD × 0.5 mm wall × 300 mm (depth standoffs/sleeves) | 1 | $26.99 | $26.99 | Amazon AU | https://www.amazon.com.au/uxcell-Brass-Thickness-Length-Tubing/dp/B0B9422DMV | 2026-12-16 |
| FullFun M3/M4/M5 SS Screw & Nut Kit | 510 pcs, 304 stainless button-head + nuts (mounts & 5 mm shafts) | 1 | $23.99 | $23.99 | Amazon AU | https://www.amazon.com.au/FullFun-Button-Head-Assortment-Stainless/dp/B0CJ3G3XK2 | 2026-12-16 |
| 1.2 mm Stiff Steel Pushrod Wire | Piano/galvanised wire for eye gimbal pushrods (~1 m) | 1 | $5.00 | $5.00 | Local hobby/hardware | **UNVERIFIED** | 2026-12-16 |
| Super Lube 21030 Synthetic PTFE Grease | 90 mL tube, NLGI 2, dielectric, PLA/PETG/silicone-safe | 1 | $29.38 | $29.38 | Amazon AU | https://www.amazon.com.au/Super-Lube-Synthetic-Syncolon-Lubricant/dp/B000XBH9HI | 2026-12-16 |
| Hangman 45KG Heavy Duty Picture Hanger | Interlocking aluminium French cleat + level + Walldogs | 1 | $20.96 | $20.96 | Bunnings | https://www.bunnings.com.au/hangman-45kg-picture-mirror-picture-hanger_p0390342 | 2026-12-16 |
| Ramset Hollow Wall Anchor Zinc (4-Pack) | 8–13 mm plasterboard, collapsing metal legs, 32 kg rated | 1 | $6.96 | $6.96 | Bunnings | https://www.bunnings.com.au/ramset-hollow-wall-anchor-zinc-8-13mm-4-pack_p1160857 | 2026-12-16 |
| **SUBTOTAL (Standard AU Retail Mechanical)** | | | | **$438.65** | | | |

### B. Verified Optional Alternatives & Fallbacks (Not Included in Subtotal Above)

| Item | Spec | Unit Price (AUD) | Supplier | URL | Evidence Date |
|---|---|---:|---|---|---|
| CRC 808 Silicone Spray (Budget Lube Alt.) | 280 g / 380 mL clear silicone spray | $13.38 | Bunnings | https://www.bunnings.com.au/crc-280g-380ml-808-silicone-permastraw_p0421648 | 2026-12-16 |
| YOKONICO 100 mL Plastic Syringes (2-Pack, Bellows Fallback) | 2× 100 mL syringes + 130 cm tubing | $14.99 | Amazon AU | https://www.amazon.com.au/Large-Syringe-100ML-Tubing-Measuring/dp/B0F2956DJG | 2026-12-16 |
| Ramset 7 × 35 mm Green Wall Plugs (25-Pack, Brick Alt.) | Solid brick/masonry plugs (10–12G screws) | $2.99 | Bunnings | https://www.bunnings.com.au/ramset-7-x-35mm-green-wall-plugs-25-pack_p2260645 | 2026-12-16 |
| DollaTek JGA25-370 12V 60RPM Gearmotor (Motor Fallback) | 25 mm metal gearbox, 4 mm D-shaft | $31.04 | Amazon AU | https://www.amazon.com.au/DollaTek-JGA25-370-60RPM-Micro-Reduction/dp/B0888CT89C | 2026-12-16 |
| Jaycar YM2758 9g SG90 Micro Servo (Local Retail Alt.) | 5V plastic gear, 1.6 kg·cm (10+ bulk: $9.45/ea) | $11.95 ($9.45 @ 10+) | Jaycar | https://www.jaycar.com.au/arduino-compatible-9g-micro-servo-motor/p/YM2758 | 2026-12-16 |
| AliExpress 10-Pack SG90 / MG90S Servos (Lean Budget Alt.) | 10× 9g micro servos (slow 2–3 wk shipping) | ~$25.00 (**UNVERIFIED**) | AliExpress | **UNVERIFIED** | 2026-12-16 |

### C. Lean Budget-Trimmed Mechanical Path (To Hit A$200–350 Total Project Cap)
To keep the **entire** artwork (including Kmart frame, MDF, ESP32/radar/PSU, peristaltic pump, and silicone) under **A$350**, apply these five swaps to the Standard Mechanical BOM:
1. **Servos:** Source 10× SG90/MG90S via AliExpress (~A$25 **UNVERIFIED**) instead of Amazon AU 2× 5-packs (A$91.80) → **saves ~A$66.80**.
2. **Bellows + Filament:** Use the **2× 100 mL syringe fallback (A$14.99)** + **1 kg PLA+ + 1 kg PETG** (skip 1 kg TPU spool A$38.99 and 2nd PLA+ spool A$26.99; use cheap foam/silicone scraps for motor isolation) → **saves A$50.99**.
3. **Bearings:** Buy **1× 20-pack 608ZZ (A$12.99)** for primary high-load gears and run lightly loaded outer idlers on greased PETG-on-steel sleeve bores (drop 2nd 608ZZ pack + MR105ZZ pack) → **saves A$32.98**.
4. **Standoffs:** Print PETG spacers painted tarnished brass instead of uxcell brass tubing → **saves A$26.99**.
5. **Lubrication:** Use Bunnings **CRC 808 Silicone Spray (A$13.38)** instead of Super Lube (A$29.38) → **saves A$16.00**.

**Resulting Lean Mechanical Total: ~A$244.89** (or **~A$215** if using salvaged/bulk M3–M5 hardware), leaving **~A$105–135** for frame, MDF, electronics, mmWave radar, silicone, and peristaltic pump within the A$350 ceiling. *(Shipping notes: Amazon AU items qualify for free delivery with Prime or first-order thresholds; Bunnings is free Click & Collect in Brisbane; Altronics has a Brisbane branch in Virginia, QLD for free pickup.)*
