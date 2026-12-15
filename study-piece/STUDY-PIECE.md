# PHASE-0 A4 STUDY PIECE — DESIGN, SHOPPING LIST, CAD & GREENLIGHT TEST PLAN
**Project:** *HUMAN ON DISPLAY* (Worker W17 — Prototype Designer)  
**Format:** A4 Landscape Study Frame (297 × 210 mm face, ~65 mm total depth off wall)  
**Target Builder:** Beginner, Brisbane QLD, Bambu Lab A1 Mini (180 × 180 × 180 mm, 0.4 mm nozzle, no AMS)  
**Target Budget:** ~A$50 Phase-0 core spend (with transparent consumables tier; 100% of hardware & consumables carry forward into the A$200–350 main piece)  
**Evidence Date:** `2026-12-16` (AUD inc. GST, Australian suppliers verified via browser & repo research packs)

---

## 1. Purpose: Why Build an A4 Study Piece First?

Before committing ~A$300 and 70–95 hours of A1 Mini print time to the 914 × 610 mm installation, this A4 miniature prototypes **every single high-risk technique** in one weekend-sized artwork you can hang on a wall:

| Technique Validated in Phase 0 | How It Maps to the 914 × 610 mm Main Piece |
|---|---|
| **Herringbone gear printing & quiet meshing** | Proves BOSL2 `mod=1.75`, `backlash=0.15`, 25° herringbone, elephant-foot chamfers, scarf seams, and printed carrier-plate centre distances before printing 60 gears. |
| **Branched gear topology + intermittent/jammed gears** | 6 active gears in 2 parallel branches off 1 motor + 1 static stripped-tooth jammed gear — proves low drag and visual storytelling. |
| **Shallow-depth pan/tilt eye + quiet servo control** | Proves 25 mm glass cabochon/reborn eye fabrication, S-curve easing, PWM-off quiet holding, and TPU/foam board decoupling. |
| **Platinum silicone casting + cure-inhibition test** | Tests 10 g cure-inhibition well on your exact PLA mould + casts one hollow mini lung dome and one textured adipose flesh patch. |
| **Silicone painting, wet-gloss gunk & permanent blood** | Tests 100% acetoxy silicone + turpentine + oil paint on silicone, matte dried acrylic blood + glossy Tamiya X-27 wet blood on rigid parts, and centrifugal gear spatter. |
| **Mini bellows-driven lung inflation** | Proves airtight 6-bolt flange clamping and visible forward membrane heave (~10–12 mm) driven by a gear crank. |
| **Real chemical rust + matte sealing** | Strips zinc from galvanised staples with vinegar, blooms real iron oxide with 3% H₂O₂ + vinegar + salt, and seals matte. |
| **Foil-wrapped MDF frame darkening** | Tests gel stain (or the $0 scuffed acrylic glaze fallback) on non-porous paper-foil fibreboard before touching the A$20 Kmart poster frame. |

---

## 2. Mini Composition (A4 Landscape: 297 × 210 mm)

```
┌─────────────────────────── 297 mm (A4 Landscape) ───────────────────────────┐
│ [Gel-stained / glazed foil-MDF frame perimeter + matte-black rear box]      │
│                                                                             │
│   ┌─────────────── GEAR FIELD (Left/Centre) ──────────────┐   ┌──────────┐  │
│   │  [G7 Static Jammed]            (G2 24T)───(G3 28T     │   │  PAN/TILT│  │
│   │   packed w/ flesh               /          + crank)───┼───▶   EYE    │  │
│   │   + wet blood          (G1 16T)                       │   │ (25 mm)  │  │
│   │                        28BYJ-48 \                     │   │ + rusted │  │
│   │                                 (G4 20T)──(G5 18T*)   │   │  staples │  │
│   │                                              \        │   └──────────┘  │
│   │  [Maker's marker note: "STUDY V0"]          (G6 22T)  │                 │
│   └───────────────────────────────────────────────────────┘   ┌──────────┐  │
│                                                               │ MINI LUNG│  │
│   [Adipose Silicone Flesh Patch draped over lower-left edge]  │ MEMBRANE │  │
│   [Gravity blood runs + centrifugal gear spatter arcs]        │ (Ø52 mm) │  │
│                                                               │ + bellows│  │
│                                                               └──────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
  * G5 has 2 clipped teeth (intermittent hitching visual).
  Rear 38 mm printed box (4 dovetailed quadrants): 28BYJ-48 + ULN2003 + Pico 2 WH + USB lead.
```

### Subsystem Breakdown
1. **Branched 7-Gear Train (`gear_train.scad`):**
   - **6 active herringbone gears** (`m=1.75 mm`, 20° PA, 25° helix, `0.15 mm` backlash, 7 mm thick, 0.4 mm top/bottom chamfer):
     - **G1 (16T Driver):** Mounts directly to the 28BYJ-48 double-flat 5 mm shaft with a built-in split-C slip-clutch relief slot so binding never strips the gearbox.
     - **Upper Branch:** `G1 (16T) → G2 (24T) → G3 (28T + eccentric crank pin, 10 mm throw = 20 mm stroke)`.
     - **Lower Branch:** `G1 (16T) → G4 (20T) → G5 (18T, 2 teeth clipped for organic stall/hitch) → G6 (22T slow idler next to eye)`.
   - **1 static jammed gear (`G7`, 20T with 3 pre-stripped teeth):** Screwed to the backing board, packed with silicone adipose flesh + dried/wet blood for zero-torque visual horror.
   - **Printed Carrier Plate (`gear_carrier_plate.stl`, 139.9 × 83.4 × 6.0 mm):** Uses BOSL2 `gear_dist()` (automatically compensating for G1's 16T profile shift!) so all 6 centre distances are locked to A1 Mini ±0.05 mm XY precision without hand-drilling MDF.
2. **One Moving Pan/Tilt Eye (`eye_mech.scad`):**
   - Hollow **25 mm eyeball** (`<4 g`) with a front recess for a **25 mm clear glass dome cabochon + printed macro iris** (or a 24 mm reborn doll eye).
   - **2-axis gimbal ring** + **shallow housing base** (67 × 67 × 22 mm) with a **perforated 12-hole flesh-anchor rim** (silicone flows through to mechanically rivet) and **two micro-servo pockets** (Pan + Tilt, sized for Feetech FS90MG / SG90 / MG90S).
   - *1-Servo vs 2-Servo Note:* The strict ~A$50 shopping list budgets **1× Feetech FS90MG** (A$7.40) — test the Pan pocket first, then move the servo to the Tilt pocket to validate both axes (or add a 2nd FS90MG for +A$7.40 for simultaneous 2-axis tracking; both carry straight into the big piece).
3. **Mini Silicone Lung Membrane + Flesh Patch + Bellows (`membrane_and_bellows.scad`):**
   - **Combo Master Mould (`membrane_master_mould.stl`, 132 × 78 × 20 mm):** Casts **three things in one ~85 g pour**: (a) an organic Ø52 mm alveolar half-relief lung dome with a 9 mm clamping flange, (b) a 46 × 46 mm dimpled adipose flesh patch, and (c) a **Ø14 mm 10 g cure-inhibition test well** in the corner.
   - **Airtight Clamp Ring + Barbed Backplate:** 6× M3 bolts pinch the cured silicone flange against a raised ridge, feeding air through a Ø6 mm barbed nipple.
   - **Drive Options (Beginner-Flexible):**
     - *With TPU 95A:* Print `mini_tpu_bellows.stl` (Ø46 mm, 5 pleats at 42°, 0.85 mm 2-wall, ~25–30 mL stroke) driven by `mini_lung_crank_link.stl` off G3's crank pin.
     - *PLA-only (no TPU spool yet):* Either connect a cheap 20–50 mL pharmacy syringe to the Ø6 mm barb, OR run `mini_lung_crank_link.stl` directly to a soft foam puck behind the silicone dome so G3's crank mechanically heaves the lung membrane ~10–12 mm forward!
4. **A4 Frame-Back Depth Box (`frame_back_box.scad`):**
   - **292 × 205 × 38 mm** rear service box split into **4 interlocking L-quadrants** (`2× quad_A` + `2× quad_B`, each ≤ 151.8 × 108.3 × 38 mm) joined by **full-height sliding dovetails + internal M3 bolt bosses**, with convection vent slots and a rear **USB power pass-through notch**.
5. **Electronics & Power (USB 5V):**
   - **Raspberry Pi Pico 2 WH** (or ESP32/Arduino Nano — see §3 Conflicts) powered over a standard **USB 5V (≥1 A) phone charger or laptop port**.
   - **Current budget check:** Pico 2 WH (~40 mA) + 28BYJ-48 half-step (~160–220 mA) + 1× unloaded FS90MG micro servo (~100–250 mA moving, 0 mA when PWM-off holding) = **~300–500 mA peak** — safe on a 5 V 1 A USB wall charger! *(Do not stall the servo while powered from a weak 500 mA laptop USB port; add a 470–1000 µF electrolytic cap across 5 V/GND if the MCU resets on servo start.)*
   - Ready-to-run starter firmware included: `firmware/study_piece_pico.py` (MicroPython) and `firmware/study_piece_esp32_nano.ino` (Arduino C++).

---

## 3. Verified AU Shopping List (Phase 0 — Target ~A$50)

### Budget Reality Check (Honest Breakdown)
Every item below is **verified in AUD from Australian suppliers** (`2026-12-16`). To stay strictly around **A$50** for Phase 0 without hiding workshop consumables, the list is split into:
- **Tier 1 (Core Phase-0 Purchase: A$53.54 ex-shipping — or A$49.94 with acetoxy caulk):** Covers the A4 frame, MCU, servo, stepper+driver, and platinum silicone trial pack — assuming you already have PLA filament, basic M3/M5 screws, sandpaper, and household vinegar/salt/acrylics.
- **Tier 2 (Full Finishing Consumables, if starting from zero: +A$53.48):** Adds acetoxy silicone caulk, oil paints, acrylics, Tamiya X-27 wet blood, glass cabochon eyes, galvanised staples, vinegar, and 3% H₂O₂. **100% of Tier 1 electronics/silicone and Tier 2 consumables carry directly into the A$200–350 big build** — the *only* Phase-0-only cost is the **A$3.50** A4 frame!

### Table 1: Tier 1 — Strict ~A$50 Core Phase-0 List

| # | Item | Spec | Qty | Unit (AUD) | Total (AUD) | Supplier (Brisbane Pickup / Shipping) | Verified URL |
|---|---|---|---:|---:|---:|---|---|
| 1 | **IKEA FISKBO Frame 21×30 cm (A4)** | Fibreboard + paper foil (same non-porous foil-MDF class as Kmart 61×91.5 cm frame) | 1 | $3.50 | **$3.50** | IKEA AU ($0 pickup Logan / North Lakes) | https://www.ikea.com/au/en/p/fiskbo-frame-black-90297426/ |
| 2 | **Raspberry Pi Pico 2 WH** | RP2350, Wi-Fi/BT, 2× UART, 16 PWM, pre-soldered headers (USB 5V; carries to big build) | 1 | $14.30 | **$14.30** | Core Electronics (A$7+ std shipping) | https://core-electronics.com.au/raspberry-pi-pico-2-wh-with-headers.html |
| 3 | **Feetech FS90MG Micro Servo** | Metal gear, 4.8–6 V, 2.2 kg·cm (1-axis test; swap to 2nd axis, or buy 2nd for +$7.40) | 1 | $7.40 | **$7.40** | Core Electronics (bundled w/ Pico) | https://core-electronics.com.au/feetech-2-2kg-micro-servo.html |
| 4 | **28BYJ-48 5V Stepper + ULN2003** | 5V, 1:64 geared stepper + driver board (19 mm deep, quiet at 4–10 RPM) | 1 | $6.34 | **$6.34** | Little Bird Electronics (shipping UNVERIFIED) | https://littlebirdelectronics.com.au/products/geared-stepper-motor-5v-w-driver |
| 5 | **Polytek PlatSil Gel-00 (200 g)** | Platinum addition-cure Shore 00-30 milky translucent (casts mini lung + flesh + cure tests) | 1 | $22.00 | **$22.00** | Barnes Products ($0 pickup Biggera Waters QLD; DG freight if shipped) | https://www.barnes.com.au/product/platsil-gel-00-prosthetic-grade |
| | **TIER 1 SUBTOTAL (ex-shipping)** | | | | **$53.54** | *($49.94 if substituting Selleys Clear Glass Silicone $18.40 — see note below)* | |

> **Alternative A4 Wood-Look Frame:** If you specifically want a light wood-grain foil to practice darkening (instead of white/black FISKBO), use **IKEA RÖDALM Birch-Effect 21×30 cm — A$11.99** ([link](https://www.ikea.com/au/en/p/roedalm-frame-birch-effect-80550041/), +$8.49). Kmart also stocks an A4 wood-look frame in Brisbane stores (~A$4–6, **UNVERIFIED** online due to Kmart bot blocking).  
> **Silicone Warning:** Do **not** skip platinum silicone in Phase 0 if you plan to buy the A$65.78 Ecoflex 00-30 kit for the big piece — acetoxy caulk cures by moisture and **cannot** detect platinum cure inhibition on your PLA filament/primer! (Note: PlatSil Gel-00 has a fast **6-minute pot life** vs Ecoflex 00-30's 45-minute pot life; pre-stage cups/brushes before mixing!)

### Table 2: Tier 2 — Finishing & Practical-FX Consumables (All Carry Into Main Build)

| # | Item | Spec / Role | Qty | Unit (AUD) | Total (AUD) | Supplier | Verified URL |
|---|---|---|---:|---:|---:|---|---|
| 6 | **Selleys Clear Glass Silicone 310 g** | 100% acetoxy clear (silicone paint base, wet-gloss coat, flesh webs, adhesive) | 1 | $18.40 | $18.40 | Bunnings ($0 C&C) | https://www.bunnings.com.au/selleys-310g-clear-glass-silicone-sealant_p1234951 |
| 7 | **Royal & Langnickel Oil Paint 15pc** | Pigments for acetoxy silicone paint & flexible silicone blood | 1 | $8.00 | $8.00 | Officeworks ($0 C&C) | https://www.officeworks.com.au/shop/officeworks/p/royal-langnickel-essentials-oil-paint-set-15-piece-da65604 |
| 8 | **Anko Acrylic Paint Set 12pk** | Matte dried blood, gear washes, $0 frame darkening glaze | 1 | $8.00 | $8.00 | Kmart ($0 C&C) | https://www.kmart.com.au/product/12-pack-acrylic-paint-set-43717972/ |
| 9 | **Tamiya X-27 Clear Red 10 mL** | Permanent hard wet-gloss blood for jammed gear & staple wounds | 1 | $3.99 | $3.99 | Hobbytech Toys AU | https://hobbytechtoys.com.au/products/tamiya-x-27-acrylic-clear-red |
| 10 | **25 mm Clear Glass Cabochons (10pk)** | Optical eyeball cornea dome (+9 spares for main build's 5 eyes) | 1 | $3.16 | $3.16 | Beads on Kelly Street AU | https://beadsonkellystreet.com.au/products/cabochon-glass-clear-25mm-round-dome-10pcs |
| 11 | **Paslode Galvanised Staples 130pk** | 12 × 2.0 mm steel staples for real chemical rusting | 1 | $6.10 | $6.10 | Bunnings ($0 C&C) | https://www.bunnings.com.au/paslode-12-x-2-0mm-100g-galvanised-staple-nail-130-pack_p2360409 |
| 12 | **Woolworths White Vinegar 2 L** | Strips zinc off galvanised staples + rust bath acid | 1 | $1.80 | $1.80 | Woolworths ($0 C&C) | https://www.woolworths.com.au/shop/productdetails/94706/woolworths-essentials-white-vinegar |
| 13 | **Gold Cross Hydrogen Peroxide 3%** | 100 mL rapid iron-oxide rust oxidiser | 1 | $5.49 | $5.49 | Chemist Warehouse ($0 C&C) | https://www.chemistwarehouse.com.au/buy/5439/hydrogen-peroxide-3-100ml |
| | **TIER 2 SUBTOTAL (ex-shipping)** | *Optional adds if not on hand: DIGGERS Turpentine $18.35, CRC 808 Silicone Spray $13.38, Bondall Gel Stain $23.47 (or use $0 acrylic glaze), 2nd FS90MG $7.40* | | | **$54.94** | | |

---

## 4. Flagged Conflicts Across Repo Research Docs (For Orchestrator Resolution)

Reading `research/mechanical.md`, `research/materials.md`, `research/electronics.md`, and `prompts/W17.md` side-by-side revealed **four direct conflicts** that Phase 0 helps resolve:

| # | Conflict Area | Document A | Document B | Phase-0 Recommendation & Resolution |
|---|---|---|---|---|
| **C1** | **Gear-Train Motors** | `mechanical.md` §4 recommends **28BYJ-48 (5V) + ULN2003** (A$4.52–6.34, quiet, 19 mm deep) and **rejects N20** (200–500 hr brush life, high-pitched whine). | `electronics.md` §4 recommends **3× GA12-N20 12V 30 RPM** (A$17.95 ea) + TB6612FNG drivers. | **Use 28BYJ-48 in Phase 0** (runs directly on USB 5V, A$6.34, tests whether its 0.3 kg·cm torque smoothly drives a 6-gear branched herringbone train). If it stalls, escalate to JGA25-370/J0064 for the big build. |
| **C2** | **Microcontroller** | `W17.md` specifies **"Arduino-nano-or-esp32"**. | `electronics.md` §2 recommends **Raspberry Pi Pico 2 WH (A$14.30)** and **rejects ATmega328P Arduino Uno/Nano** (1 UART shared with USB; cannot read 256000-baud Rd-03D radar). | **Use Pico 2 WH (A$14.30)** in Phase 0 (cheaper than ESP32-S3 A$19.99, carries 100% into the main build). Arduino `.ino` sketch is also provided if builder already owns an ESP32/Nano. |
| **C3** | **Micro Servos** | `mechanical.md` §6/§9 lists **Jaycar SG90** (A$11.95) or **DaFuRui MG90S 5-pack** (A$45.90 = A$9.18/ea). | `electronics.md` §3 recommends **Feetech FS90MG** (Core Electronics, **A$7.40** single / A$6.81 for 6+, datasheet verified). | **Use Feetech FS90MG (A$7.40)** — cheaper, in stock at Core Electronics alongside Pico 2 WH (one shipping fee), and metal-geared. |
| **C4** | **Dry Graphite Powder on Gears** | `materials.md` §7.2 recommends **Pressol Graphite Powder (A$7.80)** as *"BEST FOR GEARS — gunmetal finish + dry lubricant"*. | `mechanical.md` §2 explicitly says **"Dry graphite (AVOID): sheds black conductive dust that ruins blood/flesh paint finish and risks electronics shorts"**, recommending PTFE grease or CRC 808 Silicone Spray. | **CRITICAL SAFETY CONFLICT.** In Phase 0, **do NOT apply loose graphite to active meshing teeth** near unsealed electronics or wet blood. Use matte black PLA + silver/gunmetal acrylic dry-brushing on hubs/spokes, and lubricate teeth *only* with a tiny smear of PTFE/silicone lube *after* all painting is cured. |

---

## 5. Parametric CAD & Validated STL Set (Bambu Lab A1 Mini)

All OpenSCAD sources live in `study-piece/cad/scad/` (driven by a single `params.scad` using **BOSL2 `gears.scad`**) and all exported STLs live in `study-piece/cad/stl/`.

### Print-in-Two-Plates (Core Mechanics + Mould) + Nested Frame-Back Box
Every single file was validated with **both `trimesh` (`is_watertight` & `is_volume`) and `admesh` (0 disconnected edges)** and verified strictly within the **180 × 180 × 180 mm** Bambu Lab A1 Mini bed:

| Build Plate STL | Included Parts | Dimensions (mm) | Min Gap | Print Settings (A1 Mini, 0.4 mm nozzle) | Est. Time |
|---|---|---|---:|---|---|
| `plate_1_gears_and_eye.stl` | G1–G7 (all 7 gears), `eye_eyeball_25mm`, `eye_gimbal_ring`, `eye_housing_base`, `gear_test_coupon`, `mini_lung_crank_link` | **170.0 × 176.0 × 22.0** | 2.9 mm | PLA+ Black, **0.16 mm** layers, 4 walls, 35% gyroid, **Scarf Joint seams**, outer wall 60–80 mm/s, 0.15 mm elephant-foot comp, **0 supports** | ~3.5–4.5 hr |
| `plate_2_carrier_and_mould.stl` | `gear_carrier_plate` + `membrane_master_mould` (lung dome + flesh tray + 10 g test well) | **139.9 × 166.0 × 20.0** | 4.6 mm | PLA+ Black, **0.12 mm adaptive layers** (smooths lung dome!), 3 walls, 20% gyroid, 0 supports | ~4.5–5.5 hr |
| `plate_3_box_pair_and_clamps.stl` | `frame_box_quad_A` + `frame_box_quad_B` (nested L-pair) + `membrane_clamp_ring` + `membrane_backplate` *(print `quad_A`+`quad_B` a 2nd time for all 4 box corners)* | **176.0 × 134.0 × 38.0** | 3.0 mm | PLA+ or PETG Black, **0.20 mm** layers, 3 walls, 20% gyroid, 0 supports | ~3.0–3.5 hr |
| `mini_tpu_bellows.stl` *(optional)* | 5-pleat 42° accordion bellows (Ø46 × 83 mm, 0.85 mm 2-wall) | **46.0 × 46.0 × 83.0** | — | **TPU 95A** (dried 65°C), 0.16 mm layers, 2 perimeters, 20 mm/s, fan 25%, 0 supports | ~2.5 hr |

*(All 19 individual part STLs are also exported in `study-piece/cad/stl/` so you can reprint any single part — e.g. `gear_test_coupon.stl` first in ~20 minutes!)*

---

## 6. Step-by-Step Technique Workflow

1. **Print Coupon First (`gear_test_coupon.stl` + `G1` + `G4`, ~45 min):** Check meshing backlash by hand before printing Plate 1. Gears must spin freely with a light finger flick. If tight, increase `GEAR_BACKLASH` in `params.scad` from `0.15` to `0.20` and re-export.
2. **Frame Edge Darkening (Do Early — Needs 48–72 hr Cure):** Degrease the IKEA FISKBO / RÖDALM foil-MDF frame with soapy water + IPA. Lightly scuff-dull with 400–600 grit (do **not** sand through the paper foil!). Wipe on an ultra-thin coat of Bondall Monocel Gel Stain (or 2 translucent burnt-umber + black acrylic washes wiped along the grain), cure completely, and mist with matte clear.
3. **Chemical Rust on Staples:** Wash 10–15 Paslode galvanised staples in dish soap. Submerge in white vinegar for 12–24 hr until bubbling stops (zinc stripped). Transfer to a shallow dish of **4 parts 3% H₂O₂ + 1 part white vinegar + 1 tsp salt** for 30–60 min until bright orange-red oxide blooms. Air-dry, hairdryer-dry to halt active rust, and lock with 2 light mist coats of ultra-matt clear.
4. **Silicone Cure-Inhibition Test → Casting:** Wet-sand `membrane_master_mould.stl` (400/600 grit), wash, and dry. Brush a whisper-thin release coat (1:3 Vaseline in turpentine, wiped nearly dry). **MANDATORY:** Mix 10 g of PlatSil Gel-00 (1:1) and pour into the **Ø14 mm corner test well**. Wait 30–60 min. Only if it cures 100% tack-free, pour ~85 g into the lung dome (brush/swirl a 2.5–3.5 mm hollow coat + fill the 9 mm flange shelf) and adipose flesh tray.
5. **Silicone Painting & Wet-Gloss Gunk:** Scrub cured silicone with turpentine/IPA to strip release! Mix Selleys Clear Glass Silicone (100% acetoxy) + turpentine (1:1 to 1.5:1) + tiny dabs of oil paint (yellow ochre + pale flesh + bruised umber/crimson). Stipple translucent layers with a torn makeup sponge. Finish with a thin unpigmented acetoxy+turpentine glaze on wet seams/crests; dust matte zones lightly with cornflour after 24 hr.
6. **Permanent Blood & Spatter:** Use matte Kmart acrylic (4:2:1 crimson : burnt umber : black + water) propped vertically for gravity runs and toothbrush-flicked tangential centrifugal spatter arcs off gear edges. Apply Tamiya X-27 Clear Red (+ drop of black) strictly to fresh wet spots (jammed gear G7, staple punctures around eye). **Wipe all meshing gear teeth clean immediately!**
7. **Assembly & USB Bench Test:** Bolt `gear_carrier_plate` and `eye_housing_base` to the A4 backing board with **foam/TPU washers** under the 28BYJ-48 and servo ears (acoustic decoupling!). Assemble the 4 dovetailed `frame_box_quad` pieces with M3 bolts, route the USB cable through the rear notch, flash `firmware/study_piece_pico.py`, and run the Greenlight Test Plan below.

---

## 7. Greenlight Test Plan (Pass/Fail Criteria & Failure Diagnosis)

**Rule:** Do **not** order the full A$200–350 main-piece BOM until **all 7 gates below PASS**.

| Gate | Subsystem | What to Test | Quantitative PASS Criterion | FAIL Criterion | Failure Diagnosis & Fix |
|---|---|---|---|---|---|
| **T1** | **Quiet Herringbone Gears** | Run 6-gear branched train continuously for 30 min at 5 RPM (calm) and 10 RPM (tense) mounted on the A4 board. | Smooth rotation with zero tooth skipping or rhythmic clicking; soft low hum (**≤ 38 dB(A) at 1 m**, phone SPL meter acceptable); 28BYJ-48 case **< 35 °C**. | Motor stalls, teeth bind/click every revolution, or loud buzzing (> 45 dB(A) at 1 m). | **Binding/clicking:** Check for elephant's foot on layer 1 (re-print with `GEAR_BACKLASH=0.20` + 0.15 mm elephant-foot comp) or Z-seam blobs on flanks (enable Scarf Joint seams). **Board buzz:** Rigid metal screws coupling motor to MDF — add 3 mm foam/TPU washers under motor ears. **Hot motor:** Verify firmware sets ULN2003 pins `(0,0,0,0)` during pauses. |
| **T2** | **Eye Servo Control & Jitter** | Run `study_piece_pico.py` for 15 min: S-curve sweep 65°↔115°, snap-to-centre, and PWM-off hold. | Smooth, organic eye glide with **zero audible buzz during hold**; eyeball holds aim without drifting; MCU never resets on servo start. | Audible humming while holding, jerky chatter, or Pico USB disconnect/reset. | **Holding buzz:** Servo PWM still active — verify `release()` sets `duty_u16(0)` (or `detach()`). **Jitter/resets:** USB power sag — switch from laptop USB to a 5 V ≥1 A wall charger and add a 470–1000 µF capacitor across 5 V/GND right at the servo header. **Mechanical bind:** Ream Ø2.2 mm gimbal pivot holes with a 2 mm drill bit so eyeball swings freely with zero friction. |
| **T3** | **Silicone Cure & Adhesion** | Pour 10 g cure test → cast lung + flesh → paint with acetoxy+oil → flex lung 100× by hand. | Cure test **100% tack-free** on mould-contact face; paint/gloss glaze survives 100 flex cycles with **zero peeling, cracking, or chalking**. | Underside stays gooey/slimey; paint rubs off in sheets when flexed. | **Gooey underside (cure inhibition):** Filament additive or filler primer poisoned platinum catalyst. Seal mould with 2–3 thin coats of clear acrylic spray, dry 24 hr, re-test 10 g well. **Peeling paint:** Mould release wasn't scrubbed off (scrub hard with turpentine/IPA!) OR non-acetoxy/neutral-cure silicone caulk was used (must smell strongly of vinegar while curing!). **Tacky paint after 24 hr:** Over-thinned with turpentine — keep solvent ≤ 1.5:1 to caulk. |
| **T4** | **Mini Lung Inflation** | Clamp silicone dome in 6-bolt ring; cycle crank/bellows (or syringe) for 50 breaths. | Visible forward dome heave of **≥ 8–12 mm** on each stroke; holds air for **≥ 5 s** with minimal hiss; silent flexing. | Dome barely moves (< 3 mm) or hisses rapidly. | **Air leak at flange:** Tighten 6× M3 clamp bolts evenly in a star pattern; run a thin bead of Selleys Clear Glass Silicone under the flange if needed. **TPU bellows pinholes:** Overhangs drooped — dry TPU at 65 °C, slow to 20 mm/s, reduce fan to 25%, ensure 2 perimeters (0.85 mm). **Membrane too stiff:** Cast wall was > 5 mm thick — brush thinner (2.5–3.5 mm) on next pour. |
| **T5** | **Permanent Blood & Wet Look** | Leave finished piece hanging vertically in Brisbane ambient humidity for **72 hours**. | Zero slumping/dripping after cure; matte dried blood stays dark rust-brown and dry to touch; glossy Tamiya X-27 / acetoxy spots stay wet-looking and **not sticky to lint/ants**. | Blood stays tacky, attracts dust/insects, or looks neon-red/toy-like. | **Sticky/tacky:** Sugar/glycerin was used (forbidden!) or silicone glaze over-thinned. **Too bright red:** Real blood is dark oxidised brown-black — increase burnt umber + black ratio (4:2:1). |
| **T6** | **Chemical Rust & Sealing** | Rub sealed rusted staples firmly with a white paper towel. | Authentic multi-tone orange/brown crusty rust; **zero orange dust transfers** onto paper towel; matte finish (not shiny plastic). | Staples stayed shiny silver, OR orange powder rubs off everywhere. | **Still silver:** Galvanised zinc coat wasn't fully stripped — soak in fresh white vinegar 24 hr until bubbling completely stops before the H₂O₂ bath. **Sheds dust:** Missed or too-light matte clear coat — mist 2 more light coats of ultra-matt clear. |
| **T7** | **Foil-MDF Frame Darkening** | After 72 hr cure, perform fingernail press test on rear frame edge + inspect face under room light. | Finish does **not dent, smear, or peel** under fingernail pressure; dark aged tone with faux wood grain still faintly visible. | Sticky/smearing after 72 hr, or white/brown fuzzy MDF showing through. | **Sticky:** Oil gel stain applied too thick on impermeable foil — wipe off with turpentine, let dry, and switch to the **$0 scuffed Kmart acrylic wash + matte clear** fallback (`materials.md` §5.3). **Fuzzy MDF:** Sanded through paper foil — touch up with burnt umber + black acrylic and stop sanding! |

---

## 8. Unfinished / Physical-Testing Honest Disclosure

- **Untested on physical hardware:** All 22 STLs are mathematically verified watertight/manifold (`trimesh` + `admesh`) and sized for the A1 Mini 180 × 180 × 180 mm bed, **but have not yet been physically sliced or printed on a Bambu Lab A1 Mini**. Always print `gear_test_coupon.stl` first to dial in your exact PLA+ flow/backlash before running Plate 1.
- **28BYJ-48 torque margin:** While `mechanical.md` confirms 28BYJ-48 drives light bearing-mounted gear trains, running 5 idler gears on greased PLA-over-M5 sleeve bores (without 608ZZ ball bearings to save A$13 in Phase 0) has higher static friction than ball bearings. Lightly grease the M5 shafts with silicone/PTFE lube and confirm G2–G6 spin freely by hand before coupling G1.
- **Kmart A4 frame online price:** Kmart's website blocked automated verification; IKEA AU's **FISKBO 21×30 cm (A$3.50)** and **RÖDALM Birch-Effect 21×30 cm (A$11.99)** are verified live Brisbane-pickup substitutes.
