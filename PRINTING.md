# PRINTING.md — Bambu Lab A1 Mini Slicing Bible (*HUMAN ON DISPLAY*)

**Target Printer:** Bambu Lab A1 Mini (180 × 180 × 180 mm build volume, 0.4 mm stainless/hardened nozzle, Textured PEI plate, direct-drive extruder, **no AMS**).  
**Builder Level:** Beginner (Brisbane, QLD — warm/humid climate considerations included).  
**Companion Files:**
- Master STL catalogue & flags: `print/INVENTORY.md` and `print/inventory.csv`
- Numbered build plates (`.3mf`, `.svg`, `.json`) & estimates: `print/PLATES.md` and `print/plates/`
- Mandatory first-print calibration kit: `print/fit_test_kit/FIT_TEST_INSTRUCTIONS.md`
- Reproducible pipeline script: `print/scripts/print_pipeline.py`

---

## 1. Critical Safety & Engineering Flags (Read Before Slicing)

1. **DO NOT print or use the 3D-printed French cleats** (`cad/structure/04_wall_mounting/french_cleat_*.stl`) to hang this 10–12 kg kinetic piece. PLA and PETG creep under sustained shear load in Brisbane's 30–35 °C summers. Use the **Bunnings Hangman 45 kg aluminium French cleat** + Ramset hollow-wall anchors/stud screws (see `research/mechanical.md` §7). These STLs are intentionally excluded from the build plates.
2. **Throat artery valve is a PROP ONLY:** The peristaltic pump is positive-displacement — never restrict or close a valve on the live series blood loop (`research/fluids.md` §1.1).
3. **Reference assemblies (`ASM_*.stl`):** Files under `*/assemblies/` are full-assembly visualisations (e.g. `ASM_lung_drive_complete.stl` is 273 × 253 mm). Do **not** print them; print the individual component plates instead.
4. **Tight-fit plates (`A02_bellows_base_frame_petg.stl` & `A03_bellows_moving_platen_petg.stl`):** 174 mm long on a 180 mm bed. Disable skirt/brim or set brim width ≤ 2 mm, and ensure the front purge line does not overlap the part.
5. **Verify 24 mm eyeball vs 25 mm cabochon dome:** `cad/eyes/stl/eyeball_24mm_*.stl` must be test-fitted against your 25 mm glass cabochon domes (from W3 materials) before printing all 5 eyeballs.

---

## 2. Filament Types Per Part Group (and Why)

No AMS is needed — print everything in **solid matte black** (or neutral grey/white for eyeballs) and apply all metallic gunmetal dry-brushing, rust, blood, and marker notes by hand after printing.

| Filament | Recommended AU Spool | Assigned Part Groups | Why This Material |
|---|---|---|---|
| **PLA+ (Black)** | eSUN PLA+ 1 kg (~A$27, Amazon AU) | **Fit-test gears**, **all ~60 active & static gears**, **eye housings/gimbals/eyeballs/eyelids**, **frame depth extension segments**, **"STOP TALKING" plaque**, **escapement** | Highest stiffness, crispest involute herringbone teeth, better room-temp wear resistance than PETG, easiest to sand and paint. |
| **PETG (Black)** | eSUN HS PETG 1 kg (~A$33, Amazon AU) | **Bearing carrier plates (`plate1_*`, `plate2_*`)**, **motor brackets & electronics tray**, **standoffs & splice keys**, **pipe-highway C-clamps & junctions**, **lung bellows frame/platen/manifold** | Higher heat deflection (~70–75 °C vs PLA's ~55 °C) near warm motors/servos; ductile enough for snap-in pipe C-clamps and Brisbane summer stability without cracking. |
| **TPU 95A** | eSUN TPU 95A 1 kg (~A$39, Amazon AU) *(Optional if using 100 mL syringe fallback)* | **Lung accordion bellows (`A01`)**, **throat mini bellows (`B02`)**, **pipe gaskets/seals/diaphragms**, **motor vibration-isolation grommets**, **rear wall bumper pads** | Silent elastomeric flexing, acoustic isolation so the MDF board doesn't act as a loudspeaker, high fatigue life at low pressure (~3 kPa). |

> **Brisbane Humidity Warning:** PETG and especially **TPU 95A** absorb moisture rapidly in Brisbane humidity, causing popping, stringing, and pinhole leaks in bellows. Store spools in a sealed tub with silica gel and dry TPU at **65–70 °C for 4–6 hours** (or on the A1 Mini bed at 70 °C under a vented cardboard box) before printing bellows.

---

## 3. Recommended Print Order (Build & Test Incrementally)

Never print 35 plates blind. Print in **assembly phases** and test-fit each phase before moving on:

1. **Phase 0 — Fit-Test Calibration Kit (`plate_01` PLA+, `plate_02` PETG):**
   - Print **FIRST** (~2–3 hours total). Follow `print/fit_test_kit/FIT_TEST_INSTRUCTIONS.md`.
   - Record your winning **XY Contour / Hole Compensation** offsets for gears, 608ZZ/MR105ZZ bearings, 9g/MG996R servos, 6/12/16 mm pipe clamps, and M3–M5 heat-set inserts.
2. **Phase 1 — Structural Frame, Carrier Plates & Rear Cavity (`plate_03`–`plate_13`):**
   - Print the **main board drill jig** and **carrier plates** first so you can verify MDF hole alignment and motor fitment.
   - *Multi-copy note:* The numbered plates pack **1 copy of each unique STL**. For the full 914 × 610 mm frame perimeter, you will print multiple copies of `frame_corner` (4×), `frame_horiz` / `frame_vert` (~16–20 segments total), `standoff_*` (as needed per `cad/structure/STRUCTURE.md`), and `plate_splice_key`. Test-fit one corner + one straight dovetail joint first!
3. **Phase 2 — Gear Field & Mechanisms (`plate_14`–`plate_21`):**
   - Print **one sub-train at a time** (6 gears per plate max on a bedslinger). Verify each sub-train spins freely by finger-flick on its carrier plate before printing the next.
   - *Multi-copy note:* Check `cad/gears/GEARMAP.md` for repeated gear instances (some tooth counts appear 2–4× across the 60-gear field).
4. **Phase 3 — Eye Modules ×5 (`plate_22`–`plate_24`):**
   - Print Eye (a) Dominant Eye first and test servo linkage + 25 mm cabochon fit before printing Eyes (b)–(e).
5. **Phase 4 — Heart, Ribcage & Organ Moulds** *(when W8 CAD lands — re-run `print_pipeline.py` to auto-plate)*.
6. **Phase 5 — Lung Pneumatics & Throat Voice (`plate_25`–`plate_28`):**
   - Print the TPU lung bellows (`A01_lung_bellows_tpu.stl`) solo or as a pair, then **water/bubble-test for pinholes** before assembling the crank frame.
7. **Phase 6 — Liquid Circulation & Pipe Highway (`plate_29`–`plate_34`):**
   - Print 1× dual clamp + 1× junction first and test-fit your actual acrylic/silicone tubing before batch-printing all highway clamps.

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
| **Pipe Clamps, Junctions, Prop Valve** | PETG | 0.16–0.20 mm | **4** | 25% Gyroid | 70 mm/s | Tree (build plate only) on tees/valve body | Orient C-clamps flat so perimeter loops wrap around the snap arms |
| **TPU Accordion Bellows** | TPU 95A | **0.16 mm** | **2** (0.8 mm) | **0%** | **15–25 mm/s** | **None** | **Max volumetric speed = 3.6 mm³/s**; nozzle 230–235 °C; bed 35 °C; **part fan 20–30%**; **NO vase mode**; disable retraction or ≤ 0.4 mm |
| **TPU Gaskets, Seals, Grommets** | TPU 95A | 0.20 mm | 3 | 20% Gyroid | 20–25 mm/s | None | Same 3.6 mm³/s flow cap; glue-stick release layer on PEI |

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
