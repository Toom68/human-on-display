# PRINTING.md — Bambu Lab A1 Mini Slicing Bible (*HUMAN ON DISPLAY*)

**Target Printer:** Bambu Lab A1 Mini (180 × 180 × 180 mm build volume, 0.4 mm stainless/hardened nozzle, Textured PEI plate, direct-drive extruder, **no AMS**).  
**Builder Level:** Beginner (Brisbane, QLD — warm/humid climate considerations included).  
**Companion Files:**
- Master STL catalogue & flags: `print/INVENTORY.md` and `print/inventory.csv`
- Numbered build plates (`.3mf`, `.svg`, `.json`) & estimates: `print/PLATES.md` and `print/plates/`
- Mandatory first-print calibration kit: `print/fit_test_kit/FIT_TEST_INSTRUCTIONS.md`
- Reproducible pipeline script: `print/scripts/print_pipeline.py`

---

## 1. Critical Safety, Real-Materials & Engineering Flags (Read Before Slicing)

1. **DO NOT print or use the 3D-printed French cleats** (`cad/structure/04_wall_mounting/french_cleat_board.stl`, `french_cleat_wall.stl`) to hang this 10–14 kg kinetic piece. PLA and PETG creep under sustained shear load in Brisbane's 30–35 °C summers. Use the **Bunnings Hangman 45 kg aluminium French cleat** + Ramset hollow-wall anchors/stud screws (see `research/mechanical.md` §7). These STLs are intentionally excluded from the build plates.
2. **W26/R2 Real-Materials Exclusions (`docs/REAL_MATERIALS.md`, `docs/ART_DIRECTION.md`):** The following STLs are **excluded from build plates** because real metal/rubber replaces plastic:
   - `B05_voice_slipped_belt_tpu.stl` → use a real **Ø55×3 mm black rubber O-ring** (or salvaged printer/cassette belt, `RM-2`).
   - `B01_voice_chassis_base_petg.stl` → omit rounded tray; bolt voice pulleys & reed box directly to weathered steel plate `CP-3` or the backing board (`RM-6`).
   - `rib_R4_largest_clamp.stl` .. `rib_R7_bent_misfit.stl` (and superseded alt-branch `rib_01..04`) → use **cold-bent 6.3 mm mild steel rod** on the W15 printed pivots (`RM-1`; keep `clamp_shoe_TPU` + saddle collar on R4).
   - `01_clamp_thumbscrew_m3.stl` → use **blackened M3/M4 socket-head cap screws** (`RM-5`).
   - `mech_chain_link_8mm.stl` & `mech_sprocket_12t_p8.stl` → use **real steel chain** (`RM-3`) with smooth V-grooved idlers or pitch-matched sprockets (do not run 2 mm jack or 12.7 mm bike chain on W5's 8.0 mm-pitch sprocket).
3. **Throat artery valve is a PROP ONLY:** The peristaltic pump is positive-displacement — never restrict or close a valve on the live series blood loop (`research/fluids.md` §1.1).
4. **Reference assemblies, silicone masters & superseded duplicates:** `ASM_*.stl` reference assemblies (`ASM_lung_drive_complete.stl` is 273 × 253 mm), `cad/organs/stl/*/*_master*.stl` silicone reference shapes, `electronics_tray.stl` (byte-for-byte duplicate of `electronics_tray_logic.stl`), and the 14 superseded alternate-branch `cad/ribcage/` OpenSCAD STLs are all excluded from plates (see `print/INVENTORY.md` and `print/REGEN_NOTES.md`).
5. **Tight-fit solo plates (`plate_88` `lung_R_big_clamp_collar`, `plate_93` `A02_bellows_base_frame_petg`, `plate_94` `A03_bellows_moving_platen_petg`):** 172.8–174.0 mm long on a 180 mm bed. Each is packed **solo** on its own plate — disable skirt/brim (or brim ≤ 2 mm) and confirm the front purge line clears the part.
6. **Verify 24 mm eyeballs & Trapped Eye decision:** Test-fit `cad/eyes/stl/eyeball_24mm_*.stl` against your 24 mm reborn doll eyes / 10 mm glass domes (`docs/ART_DIRECTION.md`). Note that the **Trapped Eye** parts remain plated pending user confirmation of the W26/R2 4-eye default.

---

## 2. Filament Types Per Part Group (and Why)

No AMS is needed — print everything in **solid matte black** (or neutral grey/white for eyeballs) and apply all metallic gunmetal dry-brushing, rust, blood, and marker notes by hand after printing.

| Filament | Recommended AU Spool | Spools (W29 Lightweight) | Assigned Part Groups | Why This Material |
|---|---|---|---|---|
| **PLA+ (Black)** | eSUN PLA+ 1 kg (~A$27, Amazon AU) | **2 spools** *(1,255 g — down from 2,333 g / 3 spools)* | **Fit-test gears**, **all active & static gears + W29 flywheel/counter/needle-knob**, **slip-clutch flanges/caps**, **eye housings/gimbals/eyeballs/eyelids (4-eye default)**, **frame depth extension skirt**, **shell organ & flesh moulds (3w / 10% Lightning)**, **ribcage drive cover** | Highest stiffness, crispest involute herringbone teeth, easiest to wet-sand/fill/prime for zero-layer-line silicone organ moulds, easiest to paint. |
| **PETG (Black)** | eSUN HS PETG 1 kg (~A$33, Amazon AU) | **2 spools** *(1,550 g — down from 3,305 g / 4 spools)* | **10 kept structural layer-plate tiles (`plate1_*` ×7, `plate2_*` ×3 at 1.6–1.8 mm shell / 10% gyroid; 38 hidden tiles eliminated)**, **bearing carriers**, **motor brackets & split electronics trays**, **standoffs, splice keys & frame adapter clips**, **ribcage spine/rocker/comb/cam/mount**, **lung backing plates & clamp collars**, **pipe-highway clamps, junctions, needle valve body & pulse chambers**, **lung bellows frame/platen/manifold** | Higher heat deflection (~70–75 °C vs PLA's ~55 °C) near warm motors/servos; ductile enough for snap-in C-clamps and Brisbane summer stability without cracking. |
| **TPU 95A** | eSUN TPU 95A 1 kg (~A$39, Amazon AU) | **1 spool** *(79 g / 6 plates)* | **Lung accordion bellows (`A01`)**, **throat mini bellows (`B02`)**, **aneurysm pulse bulbs (`07_pulse_bulb_tpu`)**, **slip-clutch friction pads**, **ribcage `clamp_shoe_TPU`**, **pipe gaskets/seals/diaphragms**, **motor vibration-isolation grommets**, **rear wall bumper pads** | Silent elastomeric flexing, acoustic isolation so the MDF board doesn't act as a loudspeaker, high fatigue life at low pressure (~3 kPa). |

---

## 2.5 W29 Lightweighting Pass & Subsystem Weight Budget (5.72 kg → 2.88 kg, TARGET < 3.0 kg PASS)

To cut total printed filament below **3.0 kg** (from the W27 baseline of **5,717 g / 5.72 kg**) without sacrificing mechanical reliability, `print/inventory.csv` now carries per-part `est_mass_g` and `lightweight_tier` columns.

### Subsystem Weight Budget Table

| Subsystem | W27 Baseline (g) | W29 Lightweight (g) | Delta (g) | Key Weight-Reduction Lever |
|---|---:|---:|---:|---|
| **Structure (Frame + Tiles + Rear)** | 2,473.5 | **718.8** | −1,754.7 | Eliminate **38 hidden layer-plate tiles** occluded under W29 machinery/organs/`CP-1..3`; keep **10 structural tiles** (`plate1`: `r1_c2, r1_c3, r1_c5, r2_c3, r2_c5, r3_c1, r3_c2`; `plate2`: `r1_c2, r1_c5, r2_c1`) as 1.6–1.8 mm shells (2 walls, 10% gyroid); light rear trays & drill jig |
| **Organs, Moulds & Ribcage** | 1,701.0 | **796.4** | −904.6 | Organ mould blocks → **shell casting tools (3 walls, 10% Lightning infill)**; flesh press moulds → **2 walls, 10% Lightning**; keep ribcage mechanics & lung backing/collars at **full strength** |
| **Hydraulics (Pipe Highway)** | 517.5 | **473.8** | −43.7 | Keep all pressurised clamps, junctions, valve, bulkheads & pulse chambers at **full strength**; non-pressurised drip catchment trays (`06_drip_*`) at 3 walls / 15% gyroid |
| **Pneumatics (Bellows & Voice)** | 343.6 | **343.6** | 0.0 | **Keep 100% full strength** (high-torque crank, airtight TPU bellows) |
| **Gear Field & W29 Mechanisms** | 315.8 | **305.1** | −10.7 | Keep `anchor_trapped_eye` plated (required Train M2 idler); add W29 flywheel, needle valve, 3-drum counter & fossil gear (+48 g); delete 4 orphan spur STLs; passive edge idlers at 3 walls / 20% gyroid; big anchors already feature **5-spoke lightening cutouts** (`gears_gen.py`) |
| **Eyes (4-Eye Default)** | 171.3 | **139.5** | −31.8 | Cut Trapped Eye (`trapped_housing`, `trapped_rear_plate`, `eyeball_24mm_trapped`) per W26/R2 4-eye default |
| **Fit-Test Calibration Kit** | 194.6 | **107.0** | −87.6 | Short-use tolerance coupons sliced at 2 walls / 10% gyroid |
| **TOTAL PRINTED FILAMENT** | **5,717.3 g (5.72 kg)** | **2,884.2 g (2.88 kg)** | **−2,833.1 g (−49.6%)** | **PASS (< 3.00 kg)** — drops purchase from 8 spools → 5 spools |
| *Mounted-on-Wall Printed Mass (excl. moulds, drill jig & fit-test)* | *4,095.7 g* | ***2,193.1 g (2.19 kg)*** | *−1,902.6 g* | *Leaves generous safety margin on Bunnings 45 kg aluminium French cleat* |

### Parts That MUST Stay Full Strength (`KEEP_FULL_STRENGTH` in `print/inventory.csv`)
- **Structure & Wall Load:** all `bearing_carrier_*`, `motor_bracket_*`, `standoff_30mm_cavity`, `plate_splice_key`, `safety_tether_anchor` (PETG, 4 walls, 25–35% gyroid).
- **Ribcage & Lung Retention:** `spine_plate`, `rocker_B`, `comb_R5_R7`, `cam_stack`, `servo_mount`, `sternum_rail`, `lung_*_backing_plate`, `lung_*_clamp_collar` (PETG, 4 walls, 25% gyroid).
- **Fluid-Contact Hydraulics:** `01_clamp_*`, `02_junction_*`, `03_valve_*`, `04_bulkhead_*`, `04_pump_cradle`, `05_reservoir_*`, `07_pulse_*`, `mech_needle_valve_body` (PETG, 4–5 walls, 25–100% per `cad/hydraulics/HYDRAULICS.md`).
- **Drive Gears & Pneumatics:** all motor pinions (`pinion_28BYJ_*`), primary anchors (`M1_01_big_drive`, `anchor_rev4_occluder`), worm screw/wheel, slip-clutch hubs, and all W9 lung bellows/crank parts (`A01..A06`, `B02..B06`).

> **Brisbane Humidity Warning:** PETG and especially **TPU 95A** absorb moisture rapidly in Brisbane humidity, causing popping, stringing, and pinhole leaks in bellows. Store spools in a sealed tub with silica gel and dry TPU at **65–70 °C for 4–6 hours** (or on the A1 Mini bed at 70 °C under a vented cardboard box) before printing bellows.

---

## 3. Recommended Print Order (Smart Scheduling Around Large Organ Moulds)

Never print all 69 plates blind. Print in **assembly phases** and test-fit each phase before moving on. **Critical scheduling shift (W27):** the W8b hero organ moulds (`plate_71`–`plate_78`) are **14–28 hours per plate** AND require **2–3 days of sanding, filler-primer curing, matte sealing, and Gate G1/G2 silicone testing** (`docs/FABRICATION.md` §1.2). Interleave them early as overnight/weekend prints alongside Phase 1–2 instead of waiting until Phase 4!

1. **Phase 0 — Fit-Test Calibration Kit (`plate_01` PLA+, `plate_02` PETG):**
   - Print **FIRST**. Follow `print/fit_test_kit/FIT_TEST_INSTRUCTIONS.md`.
   - Record your winning **XY Contour / Hole Compensation** offsets for gears, 608ZZ/624ZZ bearings, 9g/MG996R servos, 6/12/16 mm pipe clamps, and M3–M5 heat-set inserts.
2. **Phase 1 — Structural Frame, 48 Custom Layer-Plate Tiles & Rear Cavity (`plate_03`–`plate_57`):**
   - Start with `plate_05`–`plate_07` & `plate_54`–`plate_56` (**main board drill jig, bearing carriers, split `electronics_tray_logic`/`power`, motor brackets, frame adapter clips**) before batching the **48 custom tiles** (`plate_08`–`plate_53`, ~1.5–2h each — ideal short daytime prints).
   - *Multi-copy note:* The numbered plates pack **1 copy of each unique STL**. For the full 914 × 610 mm frame perimeter (`plate_03`–`plate_04`), print multiple copies of `frame_corner` (4×), `frame_horiz`/`frame_vert` (~16–20 segments), `standoff_30mm_cavity`, and `plate_splice_key` per `cad/structure/STRUCTURE.md`. Test-fit one corner + one straight dovetail joint first!
3. **Early Interleave — Small Lung L & One Flesh Mould (`plate_73`–`plate_74`, `plate_85`–`plate_86`, `plate_90`–`plate_91`):**
   - Queue **Small Lung L** (`plate_73` 17h 47m overnight + `plate_74` 5h 18m) and **F3 fatpad press mould** (`plate_85`–`plate_86`, ~5.8h) *while you are still printing Phase 1–2 daytime plates*.
   - Smooth & seal `plate_73`, run **Gate G1** (cure-inhibition test on scrap) and **Gate G2** (2.5 mm hollow inflation test on `plate_90`–`plate_91` backing plate + collar) BEFORE committing 78+ hours to the Heart and Big Lung R moulds! If G2 shows ballooning, slice the optional `*_lid_core3p0*.stl` fallback lids in `cad/organs/stl/`.
4. **Phase 2 — Gear Field, Slip Clutches & Mechanisms (`plate_58`–`plate_67`):**
   - Print **one sub-train at a time** (capped at ≤ 6 gears per plate on a bedslinger), including the W23 slip-clutch flanges (`plate_65`) and TPU friction pads (`plate_67`). Verify each sub-train spins freely by finger-flick on its carrier plate before printing the next.
   - *Multi-copy note:* Check `cad/gears/GEARMAP.md` for repeated gear instances and 6× `slip_clutch_tpu_pad_24mm`.
5. **Phase 3 — Eye Modules (`plate_68`–`plate_70`):**
   - Print Eye (a) Dominant Eye first and test servo linkage + 24 mm reborn doll eye fit before printing the remaining eyes. (Confirm whether you are keeping or cutting the Trapped Eye per `docs/ART_DIRECTION.md`.)
6. **Phase 4 — Hero Organ Moulds, Flesh Moulds & Ribcage Mechanics (`plate_71`–`plate_92`):**
   - **Queue heavy hero moulds overnight/weekends:** `plate_71` (`heart_mould_block`, **27h 50m / 270 g**), `plate_75` (`lung_R_big_mould_block_A_top`, **22h 16m / 208 g**), `plate_76` (`lung_R_big_mould_block_B_bottom`, **14h 03m / 140 g**), then their lids (`plate_72`, `plate_77`–`plate_78`) and remaining flesh press moulds (`plate_79`–`plate_84`). Start sanding/priming each mould as soon as it comes off the bed so primer cure times overlap with the next print.
   - **Ribcage PETG + TPU (`plate_87`–`plate_92`):** Print `test_coupon_tolerances` (`plate_87`) first to verify M3 rod & insert clearances, then `spine_plate`, `rocker_B`, `comb_R5_R7`, `cam_stack`, and `clamp_shoe_TPU` (`plate_92`). Bend ribs R4–R7 from 6.3 mm mild steel rod (`RM-1`).
7. **Phase 5 — Lung Pneumatics & Throat Voice (`plate_93`–`plate_97`):**
   - Note tight-fit solo plates `plate_93` (`A02` base frame) and `plate_94` (`A03` moving platen). Print the TPU bellows (`plate_97`: `A01` + `B02`) from freshly dried TPU, then **water/bubble-test for pinholes** before assembling the crank frame. Use a real Ø55×3 mm black rubber O-ring instead of deleted `B05`.
8. **Phase 6 — Liquid Circulation, Pulse Chambers & Pipe Highway (`plate_98`–`plate_104`):**
   - Print 1× dual clamp + 1× junction + 1× `07_pulse_housing_petg` first and test-fit your actual acrylic/silicone tubing before batch-printing all highway clamps. Use blackened M3/M4 socket bolts (`RM-5`) instead of excluded thumbscrews.

---

## 4. Exact Bambu Studio Settings Per Part Group (A1 Mini, 0.4 mm Nozzle)

Open any `print/plates/plate_XX.3mf` in **Bambu Studio**, select **Bambu Lab A1 Mini 0.4 nozzle**, choose your filament profile, and apply these overrides:

| Part Group | Material | Layer Height | Walls | Infill | Outer Wall Speed | Supports | Critical Slicer Tweaks |
|---|---|---:|---:|---|---:|---|---|
| **Active Herringbone Gears** | PLA+ | **0.16 mm** | **4** | 35% Gyroid | **60–80 mm/s** | None | **Scarf Joint seam** (or Aligned to root); **Elephant-foot comp = 0.15 mm**; top/bottom 45° chamfer preserved; **Y-accel ≤ 5,000 mm/s²** |
| **Worm Screw (`mech_worm_screw`)** | PLA+ | **0.12 mm** | **4** | 35% Gyroid | **50 mm/s** | None | Print upright (axis Z); asymmetric teeth print support-free |
| **Static Jammed Gears** | PLA+ | 0.20 mm | 3 | 15% Gyroid | 100 mm/s | None | Cosmetic only — zero precision needed |
| **Structural Plates, Brackets, Standoffs** | PETG | **0.20 mm** | **4** | 25% Gyroid | 80 mm/s | None | Avoid grid infill (nozzle scrapes PETG); use **Gyroid**; bed 70 °C |
| **Frame Depth Extension** | PLA+ | 0.20 mm | 3 | 15% Gyroid | 100 mm/s | None | Print flat with dovetail slots up; dry-fit 1 pair first |
| **Eye Balls & Eyelid Shells** | PLA+ | **0.12 mm** | 3 | 15% Gyroid | 60 mm/s | Tree (auto, build plate only) on lids/gimbal | Orient visible dome/iris face UP so layer lines don't show under gloss |
| **Eye Housings & Yokes** | PLA+ | 0.16 mm | 3 | 20% Gyroid | 80 mm/s | Tree (auto, build plate only) | Flattest rear face on bed; verify servo pocket against Phase 0 test |
| **Hero Organ Cavity Moulds (`*_mould_block*`)** | PLA+ | **0.12 mm** *(0.08–0.12 adaptive)* | **4** | 15% Gyroid | 80 mm/s | None | Cavity face UP; **mandatory wet-sand + filler-primer + matte clear + Gate G1** before casting Ecoflex 00-30 |
| **Organ Mould Lids & Flesh Press Moulds** | PLA+ | **0.16 mm** | 3 | 15% Gyroid | 100 mm/s | None | Flat bottom down (core boss / cavity face UP); support-free |
| **Ribcage Mechanics & Lung Backing/Collars** | PETG | **0.20 mm** | **4** | 25% Gyroid | 80 mm/s | None | Print `test_coupon_tolerances` first; teardrop bores print support-free; bed 70 °C |
| **Pipe Clamps, Junctions, Pulse Chambers, Prop Valve** | PETG | 0.16–0.20 mm | **4** | 25% Gyroid | 70 mm/s | Tree (build plate only) on tees/valve body | Orient C-clamps flat so perimeter loops wrap around snap arms; `07_pulse_mold_*` smooth before casting 00-30 dome |
| **TPU Bellows (`A01`, `B02`)** | TPU 95A | **0.16 mm** | **3** (1.2 mm solid) | **100%** (rectilinear) | **25–35 mm/s** | **None** | **Max volumetric speed = 3.6 mm³/s**; nozzle 230–235 °C; bed 35 °C; `Seam = Aligned` on rear face of `A01` for airtight pleats; `0.5 mm` retraction (`PNEUMATICS.md` §4) |
| **TPU Pulse Bulbs (`07_pulse_bulb_tpu`)** | TPU 95A | **0.16 mm** | **2** (0.8 mm) | **0%** | **15–25 mm/s** | **None** | **Max volumetric speed = 3.6 mm³/s**; nozzle 230–235 °C; bed 35 °C; **part fan 20–30%**; **NO vase mode**; thin-wall compliant dome (`HYDRAULICS.md` §3.5) |
| **TPU Gaskets, Seals, Slip-Clutch Pads, Clamp Shoe** | TPU 95A | 0.20 mm | 3 | 20% Gyroid | 20–25 mm/s | None | Same 3.6 mm³/s flow cap; glue-stick release layer on PEI |

---

## 5. Common Failure Modes on the A1 Mini (and Exact Fixes)

1. **Gears bind or click rhythmically (*tick-tick-tick*):**
   - *Cause A — Elephant's foot:* Textured PEI squishes layer 1 outward by ~0.15–0.25 mm. **Fix:** Enable **Elephant foot compensation = 0.15 mm** in Bambu Studio and lightly deburr the bottom edge with a craft knife/deburring tool.
   - *Cause B — Z-seam blob on tooth flank:* **Fix:** Enable **Scarf Joint Seam** (Bambu Studio → Quality → Seam) or paint seam inside the bore/tooth valley.
2. **Small gears pop off mid-print (spaghetti failure):**
   - *Cause:* The A1 Mini is a fast **bedslinger** — rapid Y-axis jerks knock loose tall/small parts when 12+ parts share a plate.
   - **Fix:** Our plates cap gears at **≤ 6 per plate**. Wash the Textured PEI plate with **warm water + dish soap** (IPA alone smears finger oils), and cap Y-axis travel acceleration to **4,000–5,000 mm/s²**.
3. **TPU bellows have tiny pinhole air leaks on inward pleats:**
   - *Cause:* Printing single-wall vase mode, wet TPU, or 100% part cooling fan blowing thin TPU strands off 45° overhangs.
   - **Fix:** Dry TPU first; use **2 full perimeters (0.8 mm wall)** at **0.16 mm layers**, **20–25 mm/s**, **fan 20–30%**, **randomised seams** (not aligned in one vertical line). Seal any tiny pinhole after printing with a thin smear of Sil-Poxy or flexible acrylic medium.
4. **PETG sticks too aggressively to Textured PEI (rips PEI coating):**
   - *Cause:* Hot PETG bonds chemically to bare PEI if peeled warm.
   - **Fix:** Let the plate **cool completely to <30 °C** before flexing parts off, or apply a thin swipe of PVA glue stick as a release barrier.
5. **Dovetail frame joints or bearing pockets are slightly too tight:**
   - **Fix:** Do NOT hammer bearings into PLA+ (cracks the hub) or force dovetails. Use the Phase 0 Fit-Test Kit to dial in **XY Hole Compensation** (+0.05 to +0.10 mm) before batch printing.

---

## 6. Post-Processing Per Part Group

- **Active Gears (CRITICAL ORDER: Paint FIRST, Lubricate LAST):**
  1. Deburr bottom edges and check tooth valleys for tiny stringing wisps.
  2. Test-fit bearings (608ZZ / MR105ZZ) with firm thumb pressure.
  3. Prime + gunmetal/rust/blood-paint the **web and faces only** — mask or wipe **all meshing tooth flanks and bearing bores clean**!
  4. Only after all paint & clear-coat are 100% cured, brush a pea-sized smear of **Super Lube 21030 PTFE grease** (or CRC 808 silicone spray — keep spray away from unpainted parts!) onto meshing teeth.
- **Eyeballs & Eyelids:**
  - Wet-sand the visible sclera dome with **400 → 800 → 1200 grit** until layer lines vanish, paint fine red capillaries, seat the 25 mm glass cabochon + printed iris (`assets/iris/`), and clear-coat gloss.
  - Skin the exterior of rigid PLA eyelid shells with 1.5 mm Shore 00-30 silicone per `research/materials.md` §6 (keep 0.8–1.0 mm radial clearance so lids never drag on the eyeball).
- **Frame Depth Extension (PLA+ dovetails):**
  - Dry-fit all segments around the Kmart 61 × 91.5 cm frame face on a flat floor before gluing.
  - Bond dovetails with thick CA glue or 2-part epoxy, then screw through the rear flange into the store-cut MDF backing board.
- **Silicone Organ Moulds (if printed in PLA/PETG):**
  - Sand interior cavities smooth (layer lines mechanically lock cured silicone!).
  - **Mandatory cure-inhibition test:** Mix 10 g of Ecoflex 00-30 on a scrap piece of the exact primed/sealed PLA mould and wait 4 hours. If tacky, seal with 2–3 thin coats of clear acrylic spray, cure 24 hours, and re-test (`research/materials.md` §1.5).
- **Acrylic Pipe Cutting:**
  - Print a simple 15-minute U-channel mitre jig for 12 mm / 16 mm OD acrylic tube, tape the cut line, use a 32 TPI hacksaw lightly, deburr, and flush with water (never use IPA/acetone on acrylic — it crazes!).

---

## 7. Re-Running the Print Pipeline When New CAD Lands

Whenever another worker merges new STLs into `cad/` or `models/`, regenerate the entire inventory, 3MF plates, SVG diagrams, and headless slicer estimates in one command:

```bash
python3 print/scripts/print_pipeline.py --repo .
```

All outputs update deterministically in `print/INVENTORY.md`, `print/inventory.csv`, `print/PLATES.md`, and `print/plates/`.

## 8. Study Edition (A4) — W30 Parts & Verification

The A4 Study Edition (`study-piece/STUDY-PIECE.md`) has its own export/validation pipeline, using the same validators as the main piece (`cad/gears/gears_gen.validate_mesh`, `admesh` as in `cad/ribcage/build_and_validate.py`, `pack_a1_mini_plates`, `print_pipeline.estimate_part_grams`):

```bash
python3 study-piece/cad/layout/study_layout.py --check-scad   # 15-position layout, gear_dist + clearance checks
python3 study-piece/cad/w30_export.py                         # OpenSCAD/BOSL2 export, STL + plate validation, budget
```

Verification output (2026-12-16, full report: `study-piece/cad/W30_VALIDATION.md`):

```
LAYOUT VALID - 15 positions = 9 driven + 6 static fossils; flesh-packed F2, F4, G7
14 meshes: actual centre distance == BOSL2 gear_dist (max err 2.8e-14 mm); OpenSCAD vs solver 2.2e-4 mm
non-meshing tip gap >= 3.01 mm; chewed sectors >= 1.05 mm; field 2.6-4.0 mm from all four window edges
PASS 44 static/static, static/live-swept, static/eye, static/lung, eye/live-swept, lung/live-swept pairs: max overlap 0.0000 mm3
PASS fused fossil mesh phase F1-F2 / F3-F4 / F4-G7: 0.000 mm3
12 part STLs + 3 plates: watertight, admesh clean, <= 180 mm  -> OVERALL: PASS
plate_4_w30_carrier_idler_vessel  161.5 x 159.2 x 6.3   16.7 g  0.6-0.9 h
plate_5_w30_carrier_island        162.1 x 163.5 x 15.0  39.5 g  1.4-2.2 h
plate_6_w30_bl_eye_gear           147.9 x 140.8 x 8.5   22.2 g  0.8-1.2 h
W30 new 78 g + W17 reused 205 g = ~284 g PLA+, ~10-16 h (28 / 18 g/h model, not slicer output)
```

Settings: gears/idlers as §4 gear group (0.16 mm, 4 walls, 35 % gyroid, scarf seams); carriers/islands 3 walls 15–20 %; vessel clips and axle pins print solid. The W17 `plate_3_box_pair_and_clamps.stl` reports non-watertight in `trimesh` — print its four part STLs individually.
