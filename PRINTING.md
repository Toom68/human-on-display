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

| Filament | Recommended AU Spool | Spools (1-of-each, W29 Lightweighted) | Assigned Part Groups | Why This Material |
|---|---|---|---|---|
| **PLA+ (Black)** | eSUN PLA+ 1 kg (~A$27, Amazon AU) | **2 spools** *(1,578 g / 31 plates)* | **Fit-test gears**, **all active & static gears + W29 flywheel/needle valve/counter**, **slip-clutch flanges/caps**, **eye housings/gimbals/eyeballs/eyelids**, **frame depth extension segments**, **lightweight shell organ & flesh moulds** (`3w / 10% lightning`), **ribcage drive cover** | Highest stiffness, crispest involute herringbone teeth, easiest to wet-sand/fill/prime for zero-layer-line silicone organ moulds, easiest to paint. |
| **PETG (Black)** | eSUN HS PETG 1 kg (~A$33, Amazon AU) | **2 spools** *(1,138 g / 40 plates)* | **20 visible lightweight layer-plate tiles** (`1.6–2 mm shell, 3w / 10% gyroid`; 28 hidden tiles eliminated), **bearing carriers**, **motor brackets & split electronics trays**, **standoffs, splice keys & frame adapter clips**, **ribcage spine/rocker/comb/cam/mount**, **lung backing plates & clamp collars**, **pipe-highway clamps, junctions & pulse chambers**, **lung bellows frame/platen/manifold** | Higher heat deflection (~70–75 °C vs PLA's ~55 °C) near warm motors/servos; ductile enough for snap-in C-clamps and Brisbane summer stability without cracking. |
| **TPU 95A** | eSUN TPU 95A 1 kg (~A$39, Amazon AU) | **1 spool** *(73 g / 6 plates)* | **Lung accordion bellows (`A01`)**, **throat mini bellows (`B02`)**, **aneurysm pulse bulbs (`07_pulse_bulb_tpu`)**, **slip-clutch friction pads**, **ribcage `clamp_shoe_TPU`**, **pipe gaskets/seals/diaphragms**, **motor vibration-isolation grommets**, **rear wall bumper pads** | Silent elastomeric flexing, acoustic isolation so the MDF board doesn't act as a loudspeaker, high fatigue life at low pressure (~3 kPa). |

### 2.1 W29 Lightweighting Weight Budget (< 3.0 kg Target — **2.79 kg Verified**)

Total projected printed mass was cut from **5,717 g (5.72 kg, 104 plates)** down to **2,789.7 g (2.79 kg, 77 plates)** — saving **2.93 kg (51.2%)** and 3 full spools of filament (~A$93 saved):

| Subsystem | Plated Parts | Before (W27) | After (W29) | Savings | Key W29 Lightweighting Measures |
|---|---:|---:|---:|---:|---|
| **Organs, Moulds & Ribcage** | 32 | 2,516 g | **1,209.7 g** | −1,306 g | Short-use casting moulds (`*_mould_block*`, `*_mould_lid*`, `*_press_mould*`) switched to **shell design: 3 walls, 10% Lightning infill** (casting tools, not load-bearing). Ribcage drive & lung collars kept full strength. |
| **Structure (Frame & Tiles)** | 48 | 1,994 g | **697.9 g** | −1,296 g | **28 completely hidden layer-plate tiles eliminated** (see list below); 20 kept tiles switched to **1.6–2 mm shell (3 walls, 10% gyroid)**. Motor mounts, bearing carriers, standoffs & splice keys kept full strength. |
| **Hydraulics (Clamps/Tees)** | 42 | 424 g | **280.1 g** | −144 g | Kept 4w / 25% gyroid on load-bearing clamps/junctions; per-part shell model removes bulk overestimate on hollow channels & thin gutters. |
| **Pneumatics (Bellows/Voice)** | 16 | 317 g | **226.4 g** | −91 g | Kept 4w / 25% gyroid on crank frame/gears (`A02`–`A05`) and 100% solid pleats on `A01`/`B02` TPU bellows. |
| **Gears & W29 Mechanisms** | 51 | 251 g | **170.9 g** | −80 g | Extended **lightening spoke/hole cutouts** down to `rf >= 19 mm` (`Z >= 20`) in `gears_gen.py`; 4 walls + 20% gyroid on active gears (teeth stay 100% solid), 2w / 10% on static fossils; includes 6 new W29 STLs (flywheel, needle valve, tumbling counter). |
| **Fit-Test Calibration Kit** | 7 | 196 g | **133.6 g** | −62 g | Accurate per-part shell model (Phase 0 calibration kit unchanged). |
| **Eye Modules** | 20 | 113 g | **71.1 g** | −42 g | Accurate per-part shell model (thin shells & gimbals). |
| **TOTAL (1-of-each plated)** | **216** | **5,717 g** | **2,789.7 g** | **−2,927 g (−51%)** | **PASS — under 3.0 kg target (`2.79 kg`, 77 build plates)** |

**Eliminated Hidden Layer-Plate Tiles (28 tiles — 100% occluded under W29 dense machinery, organs & `CP-1..3`):**
- *Row 0 (top):* `plate2_r0_c1`, `plate2_r0_c2`, `plate2_r0_c3`, `plate2_r0_c4` (behind W29 top-edge gears, Flywheel & `P-a`)
- *Row 1 (upper-mid):* `plate2_r1_c0..c5` (all 6) + `plate1_r1_c0`, `plate1_r1_c1`, `plate1_r1_c3`, `plate1_r1_c5` (behind Heart/Ribcage, `CP-2`/Bellows, `CP-3`/Voice)
- *Row 2 (lower-mid):* `plate2_r2_c0..c5` (all 6) + `plate1_r2_c0`, `plate1_r2_c3`, `plate1_r2_c5` (behind `CP-1..3`, Pipe Highway & Lungs)
- *Row 3 (bottom):* `plate2_r3_c0`, `plate2_r3_c1`, `plate2_r3_c2`, `plate2_r3_c4`, `plate2_r3_c5` (behind `P-c`, Needle Valve, Small Lung, `P-f`, Big Lung, `P-b` & Chain)

**Parts That MUST Stay Strong (4 walls, 25% Gyroid PETG — DO NOT lightweight):**
- All `motor_bracket*`, `bearing_carrier*`, `standoff*`, `plate_splice_key`, `frame_adapter_clip`
- W15 Ribcage mechanical drive (`spine_plate`, `rocker_B`, `comb_R5_R7`, `cam_stack`, `servo_mount`)
- W8/W9 Organ & Bellows structural parts (`lung_*_backing_plate`, `lung_*_clamp_collar`, `A02`–`A05` crank frame & gears)
- W11 Hydraulic clamps, junctions, bulkheads & pump cradle (`01_clamp_*`, `02_junction_*`, `04_pump_cradle`, `04_bulkhead_*`)
- Active herringbone gears keep **4 walls** (solid tooth flanks) with **20% gyroid** web infill.

> **Brisbane Humidity Warning:** PETG and especially **TPU 95A** absorb moisture rapidly in Brisbane humidity, causing popping, stringing, and pinhole leaks in bellows. Store spools in a sealed tub with silica gel and dry TPU at **65–70 °C for 4–6 hours** (or on the A1 Mini bed at 70 °C under a vented cardboard box) before printing bellows.

---

## 3. Recommended Print Order (Smart Scheduling Around Large Organ Moulds)

Never print 104 plates blind. Print in **assembly phases** and test-fit each phase before moving on. **Critical scheduling shift (W27):** the W8b hero organ moulds (`plate_71`–`plate_78`) are **14–28 hours per plate** AND require **2–3 days of sanding, filler-primer curing, matte sealing, and Gate G1/G2 silicone testing** (`docs/FABRICATION.md` §1.2). Interleave them early as overnight/weekend prints alongside Phase 1–2 instead of waiting until Phase 4!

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
| **Active Herringbone Gears** | PLA+ | **0.16 mm** | **4** | **20% Gyroid** | **60–80 mm/s** | None | **Scarf Joint seam** (or Aligned to root); **Elephant-foot comp = 0.15 mm**; 4 walls make teeth 100% solid + W29 spoke cutouts; **Y-accel ≤ 5,000 mm/s²** |
| **Worm Screw (`mech_worm_screw`)** | PLA+ | **0.12 mm** | **4** | 30% Gyroid | **50 mm/s** | None | Print upright (axis Z); asymmetric teeth print support-free |
| **Static Jammed Fossil Gears** | PLA+ | 0.20 mm | **2** | **10% Gyroid** | 100 mm/s | None | Cosmetic only — W29 lightweight shell |
| **Layer-Plate Tiles (20 kept)** | PETG | **0.20 mm** | **3** | **10% Gyroid** | 100 mm/s | None | W29 **1.6–2 mm lightweight shell**; 28 fully hidden tiles excluded |
| **Structural Brackets, Carriers, Standoffs** | PETG | **0.20 mm** | **4** | **25% Gyroid** | 80 mm/s | None | **MUST STAY STRONG** — avoid grid infill (nozzle scrapes PETG); use **Gyroid**; bed 70 °C |
| **Frame Depth Extension** | PLA+ | 0.20 mm | 3 | 15% Gyroid | 100 mm/s | None | Print flat with dovetail slots up; dry-fit 1 pair first |
| **Eye Balls & Eyelid Shells** | PLA+ | **0.12 mm** | 3 | 15% Gyroid | 60 mm/s | Tree (auto, build plate only) on lids/gimbal | Orient visible dome/iris face UP so layer lines don't show under gloss |
| **Eye Housings & Yokes** | PLA+ | 0.16 mm | 3 | 20% Gyroid | 80 mm/s | Tree (auto, build plate only) | Flattest rear face on bed; verify servo pocket against Phase 0 test |
| **Hero Organ Cavity Moulds (`*_mould_block*`)** | PLA+ | **0.16 mm** *(0.12–0.16 adaptive)* | **3** | **10% Lightning** | 80 mm/s | None | **W29 lightweight casting shell** (saves >1.3 kg); cavity face UP; **mandatory wet-sand + filler-primer + matte clear + Gate G1** before casting Ecoflex 00-30 |
| **Organ Mould Lids & Flesh Press Moulds** | PLA+ | **0.20 mm** | **3** | **10% Lightning** | 100 mm/s | None | **W29 lightweight casting shell**; flat bottom down (core boss / cavity face UP); support-free |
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
