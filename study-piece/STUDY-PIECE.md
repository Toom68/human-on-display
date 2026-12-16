# HUMAN ON DISPLAY — STUDY EDITION (A4)
**Project:** *HUMAN ON DISPLAY* — A4 Study Edition (W17 prototype → **W30 compression density pass**)  
**Format:** A4 landscape artwork (297 × 210 mm face, 287 × 200 mm visible window inside a 5 mm rebate, ~65 mm total depth off wall)  
**Target Builder:** Beginner, Brisbane QLD, Bambu Lab A1 Mini (180 × 180 × 180 mm, 0.4 mm nozzle, no AMS)  
**Budget:** **Tier-1 shopping A$53.54 (unchanged, ≤ A$55)** — every W30 addition (3 idlers, 6 fossils, carrier, collar, spill, pins, vessel clips) is **filament-only**; vessels are painted acetoxy strands from Tier 2.  
**Evidence Date:** `2026-12-16` (AUD inc. GST, Australian suppliers verified via browser & repo research packs)

---

## 1. What This Is: A Complete Small Artwork That Also Proves the Big Build

The Study Edition is **a finished, hangable piece of HUMAN ON DISPLAY**, not a test rig. It carries the main piece's compression thesis (`docs/DECISIONS.md`, `docs/ART_DIRECTION.md`): *a victim crammed into a frame too small* — a gear field that runs into all four frame edges, dead (fossil) gears fused into the live train, flesh packed into jammed teeth and spilling out of the crushed bottom-left corner, vessels plumbed from the lung through the machinery to the eye, and the eye shoved against the right rebate as if the frame is squeezing it.

Because it is built from the same materials and techniques at 1/9 scale, it also validates every high-risk technique before the A$200–350 / 70–95 h main build:

| Technique Validated in the Study Edition | How It Maps to the 914 × 610 mm Main Piece |
|---|---|
| **Herringbone gear printing & quiet meshing** | Proves BOSL2 `mod=1.75`, `backlash=0.15`, 25° herringbone, elephant-foot chamfers, scarf seams, and printed carrier centre distances before printing 60 gears. |
| **Compressed gear field: live train + fused fossils** | 9 driven gears off 1 motor + 6 static fossils meshed into the train edges (3 "chewed" where a live gear passes, 3 flesh-packed). Proves the main piece's "nothing floating" rule and chewed-sector clearances. |
| **Shallow-depth pan/tilt eye + quiet servo control** | Proves 25 mm glass cabochon eye, S-curve easing, PWM-off quiet holding, and scripted search/sweep behaviour. |
| **Platinum silicone casting + cure-inhibition test** | 10 g cure-inhibition well on your exact PLA, hollow mini lung dome + adipose flesh patch. |
| **Frame-pressure flesh (spill + eye collar)** | Printed perforated armatures that silicone rivets through — the same method as the main piece's corner spills and organ surrounds. |
| **Vessel routing + clips** | 7 vessel runs (551 mm) in 18 printed clips: lung → gear field → eye → frame edges. Same clip/strand system as the main piece's circulation (minus the liquid). |
| **Silicone painting, wet-gloss gunk & permanent blood** | Acetoxy + turpentine + oil paint on silicone, matte acrylic blood + Tamiya X-27 wet blood, centrifugal spatter. |
| **Mini bellows-driven lung inflation** | Airtight 6-bolt flange clamping and visible ~10–12 mm membrane heave driven by G3's crank. |
| **Real chemical rust + matte sealing** | Galvanised staples de-zinced in vinegar, rusted with H₂O₂ + vinegar + salt, sealed matte. |
| **Foil-wrapped MDF frame darkening** | Gel stain (or $0 acrylic glaze) on non-porous foil fibreboard. |

### What the Study Edition does NOT have (honest scope vs the big piece)
- **No liquid circulation loop.** Vessels are solid painted acetoxy strands (or optional red silicone tube) — no pump, reservoir or flowing blood.
- **No radar tracking.** There is no Rd-03D / mmWave sensor; the eye **sweeps and searches on scripted Pico firmware patterns** (`eye_raster_search`, `eye_saccade_darts`, `eye_edge_press` in `firmware/study_piece_pico.py`) mixed into the calm / startle / tense / recovery loop.
- **One motor, one eye, one lung.** No heart, ribcage, second eye cluster or multi-motor choreography; one 28BYJ-48 drives the whole live field.
- **No ball bearings** (PLA sleeve bores on M5 bolts / printed pins) and **no LED lighting**.
- Scale: 15 gear positions vs ~60 in the main piece; the density reads the same because the A4 window is equally crowded.

---

## 2. Composition (A4 Landscape: 297 × 210 mm, W30 compression layout)

Positions are generated and validated by `study-piece/cad/layout/study_layout.py` (board coords, origin top-left, +Y down). Plan view: `study-piece/cad/layout/study_layout.png`; OpenSCAD renders: `study-piece/cad/renders/w30_assembly_top.png`, `w30_assembly_persp.png`.

```
┌───────────────────────────── 297 mm A4 landscape (5 mm rebate) ─────────────────────────────┐
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓V3▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓│
│▓    .-""-.             (F2 20T)━(F1 22T) ~~~V1~~~~~~~~~~~~~~~~~~~┐      ║╔════════╧═══════════╗ │
│▓  /  LUNG  \~~~V1~~~~~ ░flesh░   chewed                     clip ╲     ║║                    ║▓│
│▓ | membrane |          packed     by G8 ╲                         ╲    ║║   PAN / TILT EYE   ║▓│
│▓  \  Ø70   /                           (G8 24T)                    ╲~~▶║║   67 × 67 housing  ║▓│
│▓   '-.__.-'╲                               │                           ║║  25 mm glass eye   ║▓│
│V4~┊         ╲V6                            │                         ►►►║║ collar folds ►►►►►►║▓│← eye
│▓  ┊ (G7 20T)  ╲  (G3 28T)━━(G2 24T)━━━━(G1 16T driver)          ~V7~ ║╚════════════════════╝▓│  pressed
│▓  ┊ ░packed░   ╲  crank→lung   │          28BYJ-48 ╲                 ║ collar       ~V2~~~~~▶│  into
│▓  ┊ ░vs left░   ╲              │                  (G4 20T)━(G5 18T*)━━━━━(G6 22T)          ▓│  right
│▓  ┊ ░rebate ░    ~~~~(G10 20T)─┘                     │         │                            ▓│  rebate
│▓  ┊      (F4 28T)━━━━(F3 26T)  chewed by G10     (G9 24T)   (F5 26T) chewed by G5          ▓│
│▓ ▒▒▒▒▒▒▒ ░flesh░      ~~~~V5~~~~~~~~~~~~~~~~~~▶                                            ▓│
│▓▒▒SPILL▒▒ crushed                                                                          ▓│
│▓▒▒▒▒▒▒▒▒▒▒▒▒▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓V5▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓│
└─────────────────────────────────────────────────────────────────────────────────────────────┘
  ━━ meshing pair   ~~ vessel (V1–V7, 3 mm red strand)   ▒ bottom-left frame-pressure spill   ░ flesh packing
  * G5 has 2 clipped teeth (intermittent hitch).   Gear field gaps to the visible window: top 3.4 / bottom 2.6 / left 4.0 / right 3.2 mm.
  Rear 38 mm printed box (4 dovetailed quadrants): 28BYJ-48 + ULN2003 + Pico 2 WH + USB lead.
```

### Gear field — 15 positions (9 driven + 6 static fossils)

All gears: herringbone `m=1.75`, 20° PA, 25° helix, 0.15 mm backlash, 7 mm thick. Every centre distance is BOSL2 `gear_dist()`; handedness alternates along every mesh.

| Pos | Teeth | Role | Meshes with | Board XY (mm) | Part |
|---|---:|---|---|---|---|
| G1 | 16 | **Driver** on 28BYJ-48 (motor rotated 255° so ear screws clear the field) | G2, G4, G8 | (176.0, 98.0) | W17 `gear_G1_driver_16T` |
| G2 | 24 | Upper-branch idler | G1, G3, G10 | (139.7, 111.2) | W17 `gear_G2_idler_24T` |
| G3 | 28 | Crank (10 mm throw) → lung | G2 | (92.5, 94.0) | W17 `gear_G3_crank_28T` |
| G4 | 20 | Lower-branch idler | G1, G5, G9 | (193.4, 128.1) | W17 `gear_G4_idler_20T` |
| G5 | 18 | Intermittent (2 clipped teeth) | G4, G6, F5 | (229.5, 134.5) | W17 `gear_G5_intermittent_18T` |
| G6 | 22 | Slow idler pressed under eye / right edge | G5 | (265.8, 121.3) | W17 `gear_G6_occluder_22T` |
| G8 | 24 | Top-band idler (new) | G1, F1 | (182.7, 60.0) | `gear_G8_idler_24T` |
| G9 | 24 | Bottom-edge idler (new) | G4 | (186.0, 169.9) | `gear_G9_idler_24T` |
| G10 | 20 | Bottom-centre idler (new) | G2, F3 | (125.2, 151.1) | `gear_G10_idler_20T` |
| F1 | 22 | Fossil, **chewed** by G8 (±31.7° sector) | G8 (live), F2 | (148.7, 31.4) | island A |
| F2 | 20 | Fossil, **flesh-packed**, presses top rebate | F1 | (108.3, 35.0) | island A |
| F3 | 26 | Fossil, **chewed** by G10 (±27.7°) | G10 (live), F4 | (86.7, 173.3) | island B |
| F4 | 28 | Fossil, **flesh-packed**, crushed into BL spill | F3, G7 | (37.7, 155.5) | island B |
| G7 | 20 | W17 jammed gear → fused fossil, **flesh-packed** against left rebate | F4 | (33.7, 109.3) | island B |
| F5 | 26 | Fossil, **chewed** by G5 (±27.1°), bottom-right | G5 (live) | (240.5, 175.5) | island C |

"Chewed" = teeth ground away in the sector a live gear sweeps (live tip → chewed root ≥ 1.05 mm), so the fossil reads as meshed/eaten but never brakes the train. Fossil chains (F1–F2, F3–F4–G7) are fused in true mesh phase (0.000 mm³ tooth interpenetration).

### Subsystem breakdown
1. **Split carrier (`w30_carrier_A` 132 × 132 mm + `w30_carrier_B` 73 × 35 mm):** replaces the W17 carrier (which, at its original branch angles, made G3/G6, G3/G5 and G2/G4 overlap). Locks all 9 live centre distances; A and B join with an in-plane dovetail on the G4→G5 spar plus 3 M3 bolts through the board. G2–G6 run on M5 bolts as in W17; G8–G10 run on printed `w30_idler_axle_pin`s pressed down through the gear bore into the carrier (the 9 mm head retains the gear).
2. **Fossil islands (A: F1+F2, B: F3+F4+G7, C: F5):** each a single print — base, pedestals and fused fossil gears — screwed from behind the board with one M3 × 12 per fossil hub. Flesh-packed fossils have 6 radial sinew-key grooves so silicone locks into the face.
3. **Eye pressure collar (`w30_eye_pressure_collar`):** perforated 1.6 mm flange around the 67 × 67 housing, clipped by the window and cut clear of every live gear; 16 pressure folds whose spacing tightens and height rises toward the right rebate. Silicone flesh is pressed through the holes so the eye looks squeezed into the frame edge.
4. **Bottom-left frame-pressure spill (`w30_bl_spill_armature`):** terraced, perforated armature filling the corner between F4/F3 and the rebate, with fold ridges concentric on the crushed corner. Flesh patch + acetoxy gunk are built over it.
5. **Vessels (7 runs, 551 mm, 18 clips):** see §6 step 9. All runs clear every live gear tip by ≥ 5.2 mm; every clip footprint is inside the window and ≥ 4.66 mm from live tips.
6. **Pan/tilt eye (`eye_mech.scad`), mini lung + bellows (`membrane_and_bellows.scad`), frame-back box (`frame_back_box.scad`), electronics:** unchanged W17 hardware — 25 mm eyeball with cabochon, gimbal, 67 × 67 × 22 mm housing, 1× FS90MG (pan; move to tilt to test the second axis), Ø52 mm lung dome on the 6-bolt clamp ring + barbed backplate, TPU bellows or PLA-only crank/foam drive, 292 × 205 × 38 mm rear box, Pico 2 WH on USB 5 V (~300–500 mA peak).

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

> **W30 cost check:** the compression pass adds only filament (≈ 78 g PLA+) and screws from the assumed basic M3/M5 stock; vessels use the Tier-2 acetoxy + oil paint. **Tier-1 total unchanged: A$53.54 (A$49.94 alt) — under the A$55 cap.**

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

## 5. Parametric CAD, Validated STLs & Print Budget (Bambu Lab A1 Mini)

Sources: `study-piece/cad/scad/` (shared `params.scad`, BOSL2 `gears.scad`). W30 adds `w30_study_edition.scad` (all new parts + assembly preview) and the generated `w30_layout.scad`. Regenerate everything with:

```bash
python3 study-piece/cad/layout/study_layout.py --check-scad   # solve + validate layout, diff vs BOSL2
python3 study-piece/cad/w30_export.py                         # export, validate, pack plates, budget
```

### Verification (W30, full output in `study-piece/cad/W30_VALIDATION.md`)
- **Meshing:** 14 meshing pairs (8 live, 3 chewed live→fossil, 3 fused fossil) — actual centre distance = BOSL2 `gear_dist`, max error 2.8e-14 mm; OpenSCAD positions match the solver to 2.2e-4 mm (echo precision).
- **Clearance:** non-meshing tips ≥ 3.01 mm; chewed sectors ≥ 1.05 mm; gears inside window, clear of eye (6.77 mm) and lung (3.61 mm); 44 assembly-position interference pairs (static/static, static vs live swept envelopes, the real `eye_housing_base` mesh and lung, eye/lung vs live swept) = **0.0000 mm³**.
- **STLs:** all 12 new part STLs and 3 new plates are watertight, winding-consistent, positive-volume single bodies, **admesh clean**, and inside 180 × 180 × 180 mm (`gears_gen.validate_mesh` + `admesh`, same convention as `cad/ribcage/build_and_validate.py`).
- **Existing W17 STLs are untouched.** Note: `plate_3_box_pair_and_clamps.stl` reports non-watertight in `trimesh` (its four part STLs are individually watertight) — print the individual parts instead of that plate.

### Print budget — full Study Edition

Grams from `print/scripts/print_pipeline.estimate_part_grams` (PLA+, shell + infill model). Time range = 28 g/h pipeline rate → 18 g/h pessimistic for fine 0.16 mm gear layers.

| # | Print | Parts | Settings (A1 Mini, 0.4 mm) | Filament | Time |
|---|---|---|---|---:|---|
| 0 | `gear_test_coupon.stl` + `G1` + `G4` | backlash coupon first | as plate 1 | (in plate 1) | ~45 min |
| 1 | `plate_1_gears_and_eye.stl` (W17) | G1–G6, eye ×3, coupon, crank link (the loose W17 G7 on this plate is superseded — delete it in Bambu Studio or keep as a spare) | PLA+ black, 0.16 mm, 4 walls, 35% gyroid, scarf seams, 0 supports | 47 g | 1.7–2.6 h |
| 2 | `membrane_master_mould.stl` (W17) | lung dome + flesh tray + 10 g test well | 0.12 mm adaptive, 3 walls, 20% | 63 g | 2.2–3.5 h |
| 3 | `frame_box_quad_A.stl` + `frame_box_quad_B.stl`, **×2** (W17) | rear depth box | PLA+/PETG, 0.20 mm, 3 walls, 20% | 85 g | 3.0–4.7 h |
| 3b | `membrane_clamp_ring.stl` + `membrane_backplate.stl` (W17) | lung flange | 0.20 mm, 3 walls, 20% | 11 g | 0.4–0.6 h |
| 4 | `plate_4_w30_carrier_idler_vessel.stl` (161 × 159 × 6.3) | carrier A, 3 axle pins, 20 vessel clips | 0.16 mm, 3 walls, 20% (clips/pins solid) | 17 g | 0.6–0.9 h |
| 5 | `plate_5_w30_carrier_island.stl` (162 × 163 × 15) | islands A/B/C (6 fossils), carrier B | 0.16 mm, 3 walls, 15% | 40 g | 1.4–2.2 h |
| 6 | `plate_6_w30_bl_eye_gear.stl` (148 × 141 × 8.5) | G8, G9, G10, eye collar, BL spill | 0.16 mm, 4 walls / 35% gears; collar + spill 2 walls | 22 g | 0.8–1.2 h |
| — | `mini_tpu_bellows.stl` *(optional)* | 5-pleat bellows | TPU 95A dried, 0.16 mm, 2 walls, 20 mm/s | ~10 g TPU | ~2.5 h |
| | **TOTAL (PLA+)** | | | **≈ 284 g** (W17 205 g + W30 78 g) | **≈ 10–16 h** |

≈ 284 g is ~A$7 of a A$25/kg PLA+ spool you already own — filament-only, so the **Tier-1 total stays A$53.54**. Superseded W17 files kept for history (do not print): `gear_carrier_plate.stl`, `gear_G7_jammed_static_20T.stl`, `plate_2_carrier_and_mould.stl`.

### W30 hardware (from the "basic M3/M5 screws" Tier-1 assumes you own)
| Item | Qty | Use |
|---|---:|---|
| M5 × 20–25 bolt + nut | 5 | G2–G6 axles (as W17) |
| M3 × 12 screw | 6 | one per fossil hub, from behind the board |
| M3 × 16 bolt + nut | 5 | 2 stepper ears, 3 carrier A/B dovetail joint |
| M3 × 10 + nut | 6 | lung clamp ring (as W17) |
| Staples / pins | 18 | optional — clip feet are glued with acetoxy; the Ø1.4 hole takes a cut staple leg |


---

## 6. Build Sequence (Techniques + Assembly)

1. **Print coupon first (`gear_test_coupon.stl` + `G1` + `G4`, ~45 min):** check backlash by hand. Gears must spin freely with a light finger flick. If tight, raise `GEAR_BACKLASH` in `params.scad` from `0.15` to `0.20`. `w30_export.py` only rebuilds W30 parts, so regenerate the W17 coupon and test gears from `study-piece/cad/scad/` and reprint them: `for p in "COUPON gear_test_coupon" "G1 gear_G1_driver_16T" "G4 gear_G4_idler_20T"; do set -- $p; openscad -D "PART=\"$1\"" -o ../stl/$2.stl gear_train.scad; done`. Once the fit passes, regenerate G2/G3/G5/G6 the same way (`gear_G2_idler_24T`, `gear_G3_crank_28T`, `gear_G5_intermittent_18T`, `gear_G6_occluder_22T`) and re-run `w30_export.py` for G8–G10 and the plates.
2. **Frame edge darkening (do early — 48–72 h cure):** degrease the IKEA FISKBO / RÖDALM foil-MDF frame (soapy water + IPA), scuff with 400–600 grit (do **not** sand through the foil), wipe on an ultra-thin coat of gel stain (or 2 translucent burnt-umber + black acrylic washes along the grain), cure, mist matte clear.
3. **Chemical rust on staples:** wash 10–15 galvanised staples, vinegar 12–24 h until bubbling stops, then **4 parts 3% H₂O₂ + 1 part vinegar + 1 tsp salt** for 30–60 min. Dry, halt with a hairdryer, seal with 2 mist coats of ultra-matt clear.
4. **Silicone cure test → casting:** wet-sand the mould (400/600), wash, release coat (1:3 Vaseline in turpentine, wiped nearly dry). **MANDATORY 10 g test well first.** Only if 100% tack-free, pour ~85 g into the lung dome (2.5–3.5 mm hollow coat + 9 mm flange) and the adipose flesh tray.
5. **Drill the backing board from the template:** print `study-piece/cad/layout/drill_template_1to1.svg` at **100 %** (297 × 210 mm, board coords — check the outer rectangle with a ruler), tape it to the A4 backing board and drill the 21 marked holes: G1 shaft Ø10, 2 stepper ears + 3 carrier-joint bolts Ø3.4, 5 axle bolts Ø5.2 (G2–G6), 6 fossil screws Ø3.4, 4 eye-housing corner bolts Ø3.4. The eye axis is marked + at board (266.0, 50.5): `eye_housing_base` is not centred on its axis, so mount it with the servo brackets pointing left and down. Use the lung backplate as its own drilling jig (outline is on the template). Optional Ø3.5 holes at the rebate where V2–V5 meet the frame edge if you want strands to vanish behind the frame.
6. **Mount the live field:** fit carrier A and B (slide B's dovetail into A from above), M5 bolts up through board + carrier for G2–G6, bolt the 28BYJ-48 behind the board (rotated so its ears land on the carrier ear holes) with foam/TPU washers. Grease M5 shanks/pins lightly (PTFE/silicone, **no graphite**). Fit G1–G6; then set G8, G9 and G10 over their carrier holes and press each printed axle pin down through the gear bore into the carrier (head on top). Every idler must spin freely by hand **before** G1 is coupled.
7. **Mount fossils and armatures:** screw islands A, B, C from behind (1× M3 × 12 per fossil hub); rotate each island until its chewed sector faces the live gear and you see daylight while turning G1 by hand. Glue the eye collar around the eye housing and the spill armature into the bottom-left corner with acetoxy (both are shaped to clear every live tip).
8. **Flesh, packing & frame pressure:** press acetoxy + oil-paint flesh into the sinew grooves of **F2, F4 and G7** (flesh-packed jammed fossils) and build the bottom-left spill over its armature — silicone through the holes rivets it; drape the cast adipose patch over the spill so it reads as flesh squeezed out of the crushed corner. Push flesh through the collar holes and over its folds so the eye surround bunches hardest against the right rebate. Keep all flesh ≥ 1 mm off live teeth.
9. **Vessels (7 runs, 551 mm, 18 clips):**
   - *Strands:* extrude 3 mm beads of Selleys clear acetoxy (Tier 2) onto baking paper (or coat cotton string), cure 24 h, paint crimson + burnt umber oil-in-acetoxy, gloss the crests. Optional: 3 mm red silicone tube.
   - *Routes (board coords in `study_layout.py` `VESSELS`):* **V1** lung → over F2/F1 → eye (arterial, 5 clips) · **V2** eye → right edge · **V3** eye → top edge · **V4** lung → down the left edge → BL spill (4 clips) · **V5** BL spill → over F3 → bottom edge (4 clips) · **V6** lung → G3/G10 gap → field (2 clips) · **V7** eye → G1/G4 gap → field (1 clip). Lung ends tuck under the clamp-ring flange; eye ends tuck under the collar.
   - *Clips:* print 20 `w30_vessel_clip_3mm` (18 + 2 spares). Lay the strand, snap the arch over it at each marked clip point (white marks on `study_layout.png`), foot on the side shown, and fix the foot with a dab of acetoxy (or a cut rusted staple leg through the Ø1.4 hole). Blend clip arches into the strand with a thin acetoxy skin so they read as ligature knots.
10. **Silicone painting & wet-gloss gunk:** scrub cured platinum silicone with turpentine/IPA; stipple translucent acetoxy + turpentine (1:1–1.5:1) + oil paint (yellow ochre, pale flesh, bruised umber/crimson); thin unpigmented glaze on wet seams; cornflour-dust matte zones after 24 h.
11. **Permanent blood & spatter:** matte acrylic blood (4:2:1 crimson : burnt umber : black) as gravity runs and centrifugal spatter arcs off gear edges; Tamiya X-27 (+ drop of black) only on fresh wet spots (packed fossils, staple punctures around the eye, vessel ends). **Wipe all live teeth clean immediately.**
12. **Eye, lung & electronics:** fit the eye mechanism + housing, lung dome on the clamp ring + backplate, crank link from G3's pin to the bellows (or foam puck). Assemble the 4 dovetailed `frame_box_quad` pieces with M3 bolts, route USB through the rear notch, flash `firmware/study_piece_pico.py`, and run the Greenlight Test Plan.


---

## 7. Greenlight Test Plan (Pass/Fail Criteria & Failure Diagnosis)

**Rule:** Do **not** order the full A$200–350 main-piece BOM until **all 8 gates below PASS**.

| Gate | Subsystem | What to Test | Quantitative PASS Criterion | FAIL Criterion | Failure Diagnosis & Fix |
|---|---|---|---|---|---|
| **T1** | **Quiet Herringbone Gears** | Run the 9-gear driven field (G1–G6 + G8–G10) continuously for 30 min at 5 RPM (calm) and 10 RPM (tense) mounted on the A4 board. | Smooth rotation with zero tooth skipping or rhythmic clicking; soft low hum (**≤ 38 dB(A) at 1 m**, phone SPL meter acceptable); 28BYJ-48 case **< 35 °C**. | Motor stalls, teeth bind/click every revolution, or loud buzzing (> 45 dB(A) at 1 m). | **Binding/clicking:** Check for elephant's foot on layer 1 (re-print with `GEAR_BACKLASH=0.20` + 0.15 mm elephant-foot comp) or Z-seam blobs on flanks (enable Scarf Joint seams). **Board buzz:** Rigid metal screws coupling motor to MDF — add 3 mm foam/TPU washers under motor ears. **Hot motor:** Verify firmware sets ULN2003 pins `(0,0,0,0)` during pauses. |
| **T2** | **Eye Servo Control & Jitter** | Run `study_piece_pico.py` for 15 min: S-curve sweep 65°↔115°, snap-to-centre, and PWM-off hold. | Smooth, organic eye glide with **zero audible buzz during hold**; eyeball holds aim without drifting; MCU never resets on servo start. | Audible humming while holding, jerky chatter, or Pico USB disconnect/reset. | **Holding buzz:** Servo PWM still active — verify `release()` sets `duty_u16(0)` (or `detach()`). **Jitter/resets:** USB power sag — switch from laptop USB to a 5 V ≥1 A wall charger and add a 470–1000 µF capacitor across 5 V/GND right at the servo header. **Mechanical bind:** Ream Ø2.2 mm gimbal pivot holes with a 2 mm drill bit so eyeball swings freely with zero friction. |
| **T3** | **Silicone Cure & Adhesion** | Pour 10 g cure test → cast lung + flesh → paint with acetoxy+oil → flex lung 100× by hand. | Cure test **100% tack-free** on mould-contact face; paint/gloss glaze survives 100 flex cycles with **zero peeling, cracking, or chalking**. | Underside stays gooey/slimey; paint rubs off in sheets when flexed. | **Gooey underside (cure inhibition):** Filament additive or filler primer poisoned platinum catalyst. Seal mould with 2–3 thin coats of clear acrylic spray, dry 24 hr, re-test 10 g well. **Peeling paint:** Mould release wasn't scrubbed off (scrub hard with turpentine/IPA!) OR non-acetoxy/neutral-cure silicone caulk was used (must smell strongly of vinegar while curing!). **Tacky paint after 24 hr:** Over-thinned with turpentine — keep solvent ≤ 1.5:1 to caulk. |
| **T4** | **Mini Lung Inflation** | Clamp silicone dome in 6-bolt ring; cycle crank/bellows (or syringe) for 50 breaths. | Visible forward dome heave of **≥ 8–12 mm** on each stroke; holds air for **≥ 5 s** with minimal hiss; silent flexing. | Dome barely moves (< 3 mm) or hisses rapidly. | **Air leak at flange:** Tighten 6× M3 clamp bolts evenly in a star pattern; run a thin bead of Selleys Clear Glass Silicone under the flange if needed. **TPU bellows pinholes:** Overhangs drooped — dry TPU at 65 °C, slow to 20 mm/s, reduce fan to 25%, ensure 2 perimeters (0.85 mm). **Membrane too stiff:** Cast wall was > 5 mm thick — brush thinner (2.5–3.5 mm) on next pour. |
| **T5** | **Permanent Blood & Wet Look** | Leave finished piece hanging vertically in Brisbane ambient humidity for **72 hours**. | Zero slumping/dripping after cure; matte dried blood stays dark rust-brown and dry to touch; glossy Tamiya X-27 / acetoxy spots stay wet-looking and **not sticky to lint/ants**. | Blood stays tacky, attracts dust/insects, or looks neon-red/toy-like. | **Sticky/tacky:** Sugar/glycerin was used (forbidden!) or silicone glaze over-thinned. **Too bright red:** Real blood is dark oxidised brown-black — increase burnt umber + black ratio (4:2:1). |
| **T6** | **Chemical Rust & Sealing** | Rub sealed rusted staples firmly with a white paper towel. | Authentic multi-tone orange/brown crusty rust; **zero orange dust transfers** onto paper towel; matte finish (not shiny plastic). | Staples stayed shiny silver, OR orange powder rubs off everywhere. | **Still silver:** Galvanised zinc coat wasn't fully stripped — soak in fresh white vinegar 24 hr until bubbling completely stops before the H₂O₂ bath. **Sheds dust:** Missed or too-light matte clear coat — mist 2 more light coats of ultra-matt clear. |
| **T7** | **Foil-MDF Frame Darkening** | After 72 hr cure, perform fingernail press test on rear frame edge + inspect face under room light. | Finish does **not dent, smear, or peel** under fingernail pressure; dark aged tone with faux wood grain still faintly visible. | Sticky/smearing after 72 hr, or white/brown fuzzy MDF showing through. | **Sticky:** Oil gel stain applied too thick on impermeable foil — wipe off with turpentine, let dry, and switch to the **$0 scuffed Kmart acrylic wash + matte clear** fallback (`materials.md` §5.3). **Fuzzy MDF:** Sanded through paper foil — touch up with burnt umber + black acrylic and stop sanding! |
| **T8** | **Fossil field + vessels (W30)** | Run 30 min with fossil islands, flesh packing and all 7 vessel runs fitted. | No live gear ever touches a fossil, collar, spill, vessel or clip; chewed sectors on F1/F3/F5 show ≥ 0.8 mm daylight to the passing live tooth; no clip lifts. | Clicking at a fossil edge, flesh rubbing a live gear, a vessel pulled into a mesh. | **Fossil rub:** the island is rotated on its single M3 — loosen, rotate until the chewed sector faces the live gear, re-tighten. **Flesh rub:** trim cured silicone back to the printed spill/collar edge (it is shaped to clear every live tip by ≥ 0.8 mm). **Vessel creep:** add a dab of acetoxy under the clip foot. |

---

## 8. Unfinished / Physical-Testing Honest Disclosure

- **Untested on physical hardware:** all W30 STLs are mathematically verified (watertight, admesh clean, A1 Mini fit, gear_dist-exact centre distances, 0 mm³ assembly interference), **but nothing has been sliced or printed yet**. Print the coupon first.
- **Grams/time are model estimates** (`print_pipeline` shell + infill model at 28 g/h, 18 g/h pessimistic) — not Bambu Studio slicer output.
- **28BYJ-48 torque margin:** the live field grew from 6 to 9 driven gears (3 more idlers on printed pins). Fossils add no load (chewed sectors never touch). Lightly grease the M5 shafts/pins and confirm G2–G10 spin freely by hand before coupling G1; if the motor stalls at 10 RPM, remove G9 first (it is the least visible idler).
- **Carrier joint play:** the A/B dovetail has 0.2 mm clearance; set the G4–G5 mesh by hand before tightening the 3 joint bolts.
- **W17 plate 3:** `plate_3_box_pair_and_clamps.stl` reports non-watertight in `trimesh` although its part STLs are individually watertight — print the individual parts.
- **Kmart A4 frame online price:** Kmart blocked automated verification; IKEA AU **FISKBO 21×30 cm (A$3.50)** and **RÖDALM Birch-Effect 21×30 cm (A$11.99)** are verified Brisbane-pickup substitutes.
