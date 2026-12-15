# HYDRAULICS HARDWARE CAD & PLUMBING MANUAL — *HUMAN ON DISPLAY*

**Worker:** W11 (Hydraulics Hardware CAD) + W23 (Mechanical Integration Reconciled)  
**Aligned with:** `research/fluids.md` (W2), `docs/LAYOUT.md`, `docs/DECISIONS.md`, `docs/INTEGRATION.md`, `REVIEW_R2.md`  
**Target Printer:** Bambu Lab A1 Mini (180 × 180 × 180 mm, 0.4 mm nozzle, PETG + TPU 95A)  
**Status:** **DIGITALLY VALIDATED (43/43 STL & 3MF parts manifold/watertight)** — **NEEDS PRINT TEST & PHYSICAL PRESSURE TEST**

---

## 0. W29 Compression Pass — 4 mm Silicone Capillary Network & Inline Needle Valve

To eliminate bare board margins and visually web every organ to the Pipe Highway (`y=365` supply / `y=391` return), W29 adds 9 named 4 mm ID × 6 mm OD clear silicone capillary runs (`C-1a/b` through `C-9`; full canonical coordinate paths in `docs/LAYOUT.md`):

- **Live series-loop integrity preserved (W2 rule):** The active peristaltic series loop remains the single non-branching hydraulic circuit (`Pump → Heart → Supply Main → Lung Small → Lung Big → Return Main → Pump`). Capillary runs `C-5a/b`, `C-6`, `C-7a/b`, and `C-1a/b` either tap existing W11 4 mm barbs as low-volume closed static/bleed visual runs (pre-filled with T1000 red/dark-venous fluid and sealed at blind barbs) or act as secondary return detours without starving the main flow.
- **W29 Inline Needle Valve (`MECH_needle_valve` at `(312, 512)`, `cad/gears/stl/mech_needle_valve_body.stl` + `mech_needle_valve_knob.stl`):** Spliced inline on the bottom-edge capillary return `C-1a → C-1b` using 4 mm barbs. **Safety rule:** Like the Throat Valve, treat as a visual/bleed valve — never close a valve on the live peristaltic series discharge line.
- **Electrical isolation:** All capillary runs stay on the front face (`z=+12..24 mm`) and perimeter clips (`FP-1`–`FP-4`), physically separated by the 9–12 mm backing board from the rear MCU/PCA9685 tray `(767, 120)` and bottom-right PSU entry.
- **No additional hydraulic CAD required:** Uses existing W11 4 mm barbs, stainless miniature jubilee clips / black nylon P-clips, and ~2.5 m additional 4 mm ID × 6 mm OD silicone tubing.

---

## 1. Design Basis & Parametric Assumptions

All 43 printable parts are generated from a single parametric source (`src/params.py` + `src/build_all.py`). Dimensions are aligned with `research/fluids.md` (W2) and `docs/INTEGRATION.md` (canonical Y-down):

| Parameter | Locked Value | Source / Notes |
|---|---|---|
| Rigid clear mains (Pipe Highway) | **12.0 mm OD × 10.0 mm ID** clear acrylic | W2 lean recommendation + W11 spec (`MAIN_PIPE_OD = 12.0`) |
| Dual-rail centre-to-centre spacing | **26.0 mm** (matches `INTEGRATION.md` `y=365` & `y=391`) | Parametric (`HIGHWAY_RAIL_SPACING = 26.0`) |
| Pipe highway datum height | **14.0 mm** above layer plate | Identical across all clamps & junction blocks for dead-level runs |
| Organic vessels (arteries/veins) | **4.0 mm ID × 6.0 mm OD** clear silicone | W2 verified eBay AU listing (`ORGANIC_TUBE_ID = 4.0`) |
| Pump leads | **3.0 mm ID × 5.0 mm OD** BPT/silicone | Fits 4 mm barbs with warm-water stretch |
| Peristaltic pump envelope | **Up to 82 × 44 × 44 mm** bay | Fits **both** Kamoer KPHM100 (~79×42.5×42.5 mm, UNVERIFIED dims) and generic 60×40×40 mm 12V pumps |
| Backing board thickness | **9–12 mm** MDF/ply (bulkhead clamps 6–15 mm) | Store-cut; zero builder woodwork |
| Rear service cavity depth | **30.0 mm** behind backing board | Reservoir is 28.3 mm total; pump recesses through board slot (see §3.3) |
| Fasteners | **M3 & M4 stainless** (matches W4 BOM kit) | Captive hex nut pockets + self-tapping 2.8 mm PETG bosses |
| Fluid | **Thermaltake T1000 Red** (PG-based coolant) | W2 §4; **treat as staining** — leak containment is mandatory |

> **Regenerating for different pipe/tube sizes (e.g., 16 mm OD acrylic mains):** Edit `src/params.py` and run `python3 src/build_all.py`. All 43 STLs, 3MFs, validation reports, and preview sheets regenerate in ~13 seconds.

---

## 2. Complete Part Inventory & Print Settings (Bambu Lab A1 Mini)

All 43 parts are validated **watertight, single-body, manifold**, and fit comfortably inside 180 × 180 × 180 mm (largest part: `06_drip_gutter_segment` at 162.0 × 42.5 × 32.0 mm).

### 2.1 Print Quantity & Material Schedule

| Subsystem | Part File (`stl/` & `3mf/`) | Material | Build Qty | Bounding Box (mm) | Notes |
|---|---|---|---:|---|---|
| **1. Pipe Clamps** | `01_clamp_dual_base` | PETG | 6–8 | 22 × 80 × 14 | Bolt every 100–150 mm along highway |
| | `01_clamp_dual_cap` | PETG | 6–8 | 22 × 58 × 14 | Side-slotted keyhole ears (tool-free lift-off) |
| | `01_clamp_single_base` | PETG | 2–4 | 22 × 52 × 14 | Single-rail ends / transitions |
| | `01_clamp_single_cap` | PETG | 2–4 | 22 × 32 × 14 | Side-slotted cap |
| | `01_clamp_gasket_tpu` | TPU 95A | 14–20 | 16 × 17 × 21 | Split C-sleeve liner (or use 12×2 mm O-rings) |
| | `01_clamp_thumbscrew_m3` | PETG | 22–30 | 15 × 15 × 11 | Press-fit onto M3×20 mm hex bolts |
| **2. Junctions** | `02_junction_tee_detour` | PETG | 2–4 | 62 × 60 × 26 | **Primary:** internal septum forces 100% series detour |
| | `02_junction_tee_straight` | PETG | 1–2 | 52 × 60 × 26 | Straight-through + 1 branch (throat stub / bleed) |
| | `02_junction_cross` | PETG | 0–1 | 52 × 76 × 26 | Optional dual-branch cross |
| | `02_junction_end_barb` | PETG | 4 | 52 × 44 × 26 | Highway ends (`x≈70` & `x≈865`) |
| | `02_junction_gland_collar` | PETG | 8–12 | 22 × 30 × 9 | 2-bolt compression flange per 12 mm socket |
| | `02_junction_tpu_seal` | TPU 95A | 8–12 | 16 × 16 × 5 | Conical packing ring per 12 mm socket |
| **3. Throat Valve** | `03_valve_body` | PETG | 1 | 79 × 44 × 18 | Raised internal weir/seat + 4 mm barbs |
| | `03_valve_bonnet` | PETG | 1 | 30 × 30 × 18 | Octagonal turret with M10×1.75 thread |
| | `03_valve_diaphragm_tpu` | TPU 95A | 1 | 30 × 30 × 3 | Isolates liquid from stem (zero stem leak!) |
| | `03_valve_stem` | PETG | 1 | 11 × 11 × 26 | M10×1.75 plunger + 5 mm square tang |
| | `03_valve_handwheel` | PETG | 1 | 43 × 43 × 7 | 8-spoke industrial wheel (paint aged red) |
| **4. Pump & Bulkhead** | `04_pump_cradle` | PETG | 1 | 124 × 84 × 22 | Universal 60–80 × 40–43 mm pump bay |
| | `04_pump_clamp_bar` | PETG | 1 | 16 × 58 × 7 | Optional rigid top saddle (or use Velcro strap) |
| | `04_pump_grommet_tpu` | TPU 95A | 4 | 19 × 19 × 12 | Hourglass vibration-isolation mounts |
| | `04_bulkhead_body` | PETG | 2 | 25 × 22 × 67 | M14×2.0 through-board fitting (inlet & outlet) |
| | `04_bulkhead_nut` | PETG | 2 | 25 × 22 × 8 | Matching M14×2.0 hex locknut |
| | `04_bulkhead_gasket_tpu` | TPU 95A | 4 | 22 × 22 × 2 | 2× per bulkhead (front + rear of MDF) |
| **5. Fill / Drain** | `05_fill_bleed_body` | PETG | 1 | 72 × 38 × 28 | High-point inline tee + M16×2.0 syringe riser |
| | `05_fill_bleed_cap` | PETG | 2 | 24 × 24 × 14 | Knurled M16×2.0 cap (fits fill port + reservoir) |
| | `05_fill_bleed_gasket_tpu` | TPU 95A | 2 | 14 × 14 × 2 | Cap face-seal disc |
| | `05_drain_body` | PETG | 1 | 72 × 36 × 28 | Low-point tee + protected internal drain barb |
| | `05_drain_cap` | PETG | 1 | 27 × 22 × 15 | Knurled M14×2.0 cap with tether-cord lug |
| | `05_drain_gasket_tpu` | TPU 95A | 1 | 12 × 12 × 2 | Cap face-seal disc |
| **6. Drip System** | `06_drip_gutter_segment` | PETG | 4 | 162 × 43 × 32 | Modular 150 mm sloped (1.8°) lap+dovetail gutter (`X=160..760`, clears Crossed-Out Eye `(110,470)`) |
| | `06_drip_gutter_endcap` | PETG | 1 | 17 × 36 × 22 | Upstream high-end plug |
| | `06_drip_sump_window` | PETG | 1 | 92 × 73 × 54 | Visible tell-tale sponge window sump at `(185, 480)` |
| | `06_drip_sponge_carrier` | PETG | 1 | 75 × 39 × 24 | Slide-out tray for white cellulose/melamine sponge |
| | `06_pump_drip_tray` | PETG | 1 | 146 × 74 × 27 | Rear catchment tray + 27 mm electronics splash shield (fits 30 mm rear cavity, R3-B2 fix) |
| **7. Reservoir** | `05_reservoir_body` | PETG (clear) | 1 | 118 × 64 × 23 | ~42 mL baffled rear-cavity header/de-aerator |
| | `05_reservoir_lid` | PETG (clear) | 1 | 76 × 54 × 5 | 6-bolt cover plate |
| | `05_reservoir_gasket_tpu` | TPU 95A | 1 | 76 × 54 × 2 | Full-perimeter sealing gasket |
| **8. Pulse Chambers & Anti-Kink (W23 / R2)** | `07_pulse_housing_petg` | PETG | 2 | 69 × 46 × 13 | Inline 4 mm barbed saddle + Ø15 mm chamber + 1.6 mm downstream restriction orifice |
| | `07_pulse_bulb_tpu` | TPU 95A | 2 | 26 × 26 × 17 | Path A: direct-printed 0.85 mm thin-wall 2-pleat compliant aneurysm dome |
| | `07_pulse_clamp_ring_petg` | PETG | 2 | 28 × 28 × 4 | 4-bolt M3 compression bezel ring (clamps either TPU or cast silicone dome) |
| | `07_pulse_mold_outer_petg` | PETG | 1 | 39 × 39 × 21 | Path B: outer mould shell for casting Shore 00-30 Ecoflex silicone aneurysm dome |
| | `07_pulse_mold_core_petg` | PETG | 1 | 39 × 39 × 22 | Path B: inner mandrel (1.2 mm wall gap, 4 alignment pins + overflow vents) |
| | `07_return_bend_guide_petg` | PETG | 1 | 39 × 58 × 10 | Right-end `(875, 378)` R=24 mm 180° anti-kink tube guide (`865, 365→391`) |

### 2.2 Slicer Settings for Watertight FDM Parts (Bambu Studio, A1 Mini)

> **HONESTY WARNING (aligned with W2 `research/fluids.md` §2.4 & §5.8):** Standard FDM prints can weep slowly through microscopic inter-layer pores. Every fluid-contact part below **MUST** be sliced for watertightness, sealed internally if needed, and pass the 24-hour water+dye bench test (§6) before final fluid. If any printed wetted part still weeps, use the **Zero-Printed-Wetted-Parts Fallback** (§3.4).

- **Structural dry parts** (clamps, pump cradle, handwheel, drip gutters): PETG, 0.20 mm layers, 3–4 walls, 25% gyroid infill. Seal drip gutter floor seams with a thin smear of clear neutral-cure silicone.
- **Fluid-contact PETG parts** (junctions, valve body, bulkheads, fill/drain, reservoir):
  - **Layer height:** `0.16 mm` (tighter interlayer fusion).
  - **Walls:** `5 perimeters` (2.0 mm solid shell) + **100% rectilinear infill** on all fluid chambers and barbs.
  - **Flow ratio:** `1.02` (2% deliberate over-extrusion to close micro-voids).
  - **Nozzle temp:** Upper end of PETG range (`245–255 °C`) with **part cooling fan ≤ 30%** for maximum layer-to-layer weld strength.
  - **Seam position:** `Random` (prevents a continuous vertical Z-seam leak channel).
  - **Supports:** Organic tree supports *only* on horizontal barbs and under `04_bulkhead_body` hex flange (zero supports inside internal fluid bores).
  - **Optional waterproofing insurance:** Swish a thin coat of 2-part clear epoxy or brush thin neutral-cure silicone over internal wetted walls and cure 24 h (keep clear of O-ring grooves and threads).
- **TPU 95A gaskets & grommets:** `0.16 mm` layers, `100% infill` (gaskets) or `25% gyroid` (pump isolation grommets for softer acoustic compliance), `20–25 mm/s` max speed, `3.6 mm³/s` max volumetric flow.

---

## 3. Key Engineering Decisions

### 3.1 Deliverable 3 — Throat Artery Valve Evaluation
- **Candidate A (FDM Ball/Gate Valve):** Rejected. Moving balls/gates at 4 mm scale suffer from FDM layer-line abrasion and dynamic stem-seal weeping under months of static head.
- **Candidate B (Dummy Non-Functional Prop Only):** Safe, zero leak path, but cannot hold live fluid pressure if the builder wants real red fluid up to the valve inlet.
- **Chosen Design — Two-Part Diaphragm Shutoff Valve (`03_valve_*`):**
  - A clamped **TPU 95A diaphragm** separates the wetted chamber from the M10×1.75 threaded bonnet and stem completely — **zero dynamic stem seal**.
  - Screwing the 8-spoke handwheel down presses the TPU diaphragm onto a rounded internal weir, holding **>0.3 bar** dead-tight.
  - **CRITICAL SAFETY RULE (per W2 §1.1 & §5.6):** A peristaltic pump is positive-displacement — **NEVER install a closed valve in series downstream of the pump.** Mount this valve **ONLY** on the dead-end throat branch (relocated in W23 to canonical **`(715, 290)`** to clear REV4 Eye `(795, 330)` by >30 mm; duplicate W9 `B08` valve body deleted, optional W9 `B08_alt_scalloped_handwheel_for_W11_petg.stl` fits stem), OR run the throat artery as a **pre-filled, sealed dark-fluid decorative stub** (W2 §5.6 recommendation) so the live loop has zero dead legs and zero extra leak paths.

### 3.2 Deliverable 7 — Reservoir Decision: Header Reservoir vs Sealed Loop
- **Pure Sealed Loop (No Reservoir):** Rejected. Silicone tubing is vapour-permeable; in Brisbane's warm climate, losing even 2–3 mL over weeks pulls static air gaps into the clear 12 mm pipe highway and makes initial bleeding miserable for a beginner.
- **Chosen Design — Compact ~42 mL Baffled Header / Expansion Reservoir (`05_reservoir_*`):**
  - Outer envelope `76 × 54 × 28.3 mm` (body + TPU gasket + bolted lid) — **fits cleanly inside the 30 mm rear service cavity**.
  - **Four functions in one part:** (1) Automatic **de-aerator / bubble trap** via internal vertical baffle, (2) **3–6 month evaporation buffer**, (3) **thermal expansion air cushion** (~10 mL headspace keeps static pressure <0.1 bar across 15–35 °C Brisbane swings), (4) **top M16×2.0 fill/bleed port**.
  - **Placement rule (W2 §5.3):** Always plumb the header reservoir on the **return side (immediately upstream of the pump inlet)**, never between pump outlet and arteries, so its air cushion does not damp visible arterial pulsation!

### 3.3 Rear Service Cavity Depth Budget (Pump Fit)
- **Constraint:** Rear service cavity is **30 mm**, while verified 12V peristaltic pumps (Kamoer KPHM100 ~42.5 mm, generic ~40 mm) exceed 30 mm.
- **Solution:** Mount `04_pump_cradle` over a store-cut slot/pocket in the 9–12 mm MDF backing board (per W2 §5.7 & `docs/DECISIONS.md`) so the pump body recesses ~12 mm into the board thickness and protrudes **≤ 29 mm** into the rear cavity (hidden on the front behind a layer-plate gear/cover at `(150,150)`). All 4 mounting bolts pass through `04_pump_grommet_tpu` hourglass isolators — **zero metal-to-MDF contact**.

### 3.4 Hybrid Zero-Printed-Wetted-Parts Fallback (W2 §5.8 Alignment)
If print testing reveals weeping in any printed wetted junction block, the builder can keep 100% of the printed clamps (`01_clamp_*`), pump mount (`04_pump_*`), drip containment (`06_drip_*`), and throat valve prop (`03_valve_*`), and substitute off-the-shelf **Pope 10 mm clear vinyl sleeves + brass 10→4 mm barbed reducers + stainless mini clamps** (from `research/fluids.md`) concealed inside our printed flange clamps.

### 3.5 Deliverable 8 — R2 Compliant "Aneurysm" Pulse Chambers (`07_pulse_*`) & Anti-Kink Return Guide
Addresses `REVIEW_R2.md` §P0-3 (*rigid 12 mm acrylic pipes cannot visibly flex on a peristaltic pulse*):
- **Two canonical inline locations (Y-down, verified collision-free against W5 gears, W15 ribcage, W11 pipes, and drip gutter):**
  1. **Heart Splice Pulse Chamber — `(215, 342)`** (`Z = 0..29 mm`): inline between Heart `(190, 240)` and Supply Main `Y = 365` (clears W15 ribcage `Y <= 322` by 7 mm and Supply Main top `Y = 359` by 4 mm).
  2. **Lung Splice Pulse Chamber — `(585, 480)`** (`Z = 0..29 mm`): inline on the Lung Big detour between `(520, 365)` and Lung Big `(710, 440)` (clears Drip Gutter `Y <= 463` by 4 mm, Lung Big `X >= 655` by 36 mm, and Cam Tapper `(663.2, 488.6)` by >25 mm).
- **Amplified visible swell:** `07_pulse_housing_petg` has a full `2.6 mm` inlet bore into a `Ø15 mm` chamber followed by a gentle **`1.6 mm` downstream restriction orifice**, converting each peristaltic roller bolus into a `~0.10–0.25 bar` local transient pressure pulse that visibly inflates the thin dome.
- **Two drop-in dome options (same housing + 4-bolt `07_pulse_clamp_ring_petg`):**
  - **Path A (Direct-Printed TPU 95A):** `07_pulse_bulb_tpu` (`0.85 mm` thin-wall 2-pleat bellows-cap, prints upright support-free).
  - **Path B (Recommended — Cast Shore 00-30 Ecoflex Silicone):** Pour leftover organ Ecoflex 00-30 into `07_pulse_mold_outer_petg` and press `07_pulse_mold_core_petg` home (`1.2 mm` wall, 4 alignment pins + overflow vents). Soft 00-30 swells **3–5×** more visibly than TPU 95A at low pump pressure.
- **Right-End Anti-Kink Guide (`07_return_bend_guide_petg`) at `(875, 378)`:** Sweeps the `4×6 mm` silicone tube around an `R = 24 mm` snap-in C-channel (`> 20 mm` min bend radius) between `(865, 365)` and `(865, 391)`.

![R2 Pulse Chambers & Anti-Kink Guide](renders/sheet_4_pulse_chambers_and_guide.png)

---

## 4. Series Loop Routing Schematic & W29 Pipe Integration (6b)

Per `docs/DECISIONS.md` and `research/fluids.md §5.2`, **the live pumped loop is strictly pure series** (parallel 4 mm branches off a 10 mm ID main suffer ~390× higher flow resistance and starve).

### 4.1 W29 Pipe Integration — Breaking the "Two Bars Across a Painting" Read
To make the Pipe Highway read as an integrated **organ-and-machine circulatory system** rather than two horizontal bars laid on top of the canvas (`docs/DECISIONS.md` 2026-12-16):
1. **Four Dive-Behind / Swallowing Points (interrupted horizontal run):**
   - `X = 75–148`: pipes dive under `CP-1` lower steel clamp apron.
   - `X = 225–288`: `P-d` silicone flesh/fascia web grows **over** both mains, pinching them at the heart-ratchet boundary.
   - `X = 548–628`: `CP-2` cutaway steel shroud bridges over both bare mains (notched clear of `(520,365)` and `(650,391)`).
   - `X = 780–842`: `CP-3` lower steel cuff clamps over both mains right before the `(875, 378)` return U-bend presses against the right frame wall.
2. **Visible Branch Tees (existing W11 junction hardware + stainless jubilee clips + brass barbs):**
   - `(155, 365)` aortic splice → Pulse Chamber #1 `(215, 342)` → Heart `(190, 240)`
   - `(300, 365)` detour tee → Lung Small `(400, 470)` + south bleed branch to **W29 Inline Needle Valve `(312, 512)`**
   - `(520, 365)` detour tee → Pulse Chamber #2 `(585, 480)` → Lung Big `(710, 440)`
   - `(715, 365)` straight tee → Throat Valve `(715, 290)` **CLOSED** → greyed throat `(855, 140)`
   - `(430, 391)` & `(650, 391)` return collector tees receiving venous returns from both lungs & bottom capillary web
3. **Whole-Board 4 mm Silicone Capillary Network (`CAP-1..4`, sealed static-filled dark fluid):**
   - `CAP-1` (upper-left arterial): Heart `(185,185)` → `(120,145) → (90,95) → (200,72)` → Dominant Eye `P-a` `(350,125)`.
   - `CAP-2` (upper-right venous): Dominant Eye `(395,145)` → behind Flywheel `(510,95) → (650,130)` → `P-e`/`STATIC_02 (675,220)` → Throat Valve `(715,290)`.
   - `CAP-3` (left-edge pinned return): Heart `(160,295)` → behind `CP-1` → pinned against left frame `(42,340) → (36,445)` → Crossed-Out Eye `(110,470)` → `P-c (95,575)`.
   - `CAP-4` (bottom-edge return): `P-c (130,578)` → `(240,582)` → **Needle Valve `(312,512)`** → under Lung Small `(400,540)` → past Tumbling Counter `(556,534)` (clears radar `(457,580)`) → Lung Big `(685,505)` → `(840,568)` → right edge `(882,470)` → return end `(865,391)`.
   - *Fluid engineering note:* `CAP-1..4` are pre-filled with darkened T1000 fluid and dead-ended with tiny silicone plugs at their hidden barb seats (using standard W11 4 mm barbs) so they add zero leak paths and zero flow starvation to the live pumped series loop.

```
FRONT FACE (914 x 610 mm, canonical Y-down) — Pipe Highway at P2 plane (+24 mm)
================================================================================
  [High Point: 05_fill_bleed_body above heart (190,145) clearing W15 ribcage]
  [Pulse Bulb #1: (215,342) inline between Heart (190,240) & Supply Main]
                                                                 (855,140)
  (70,365)                                                       THROAT
  [End Barb]═══[Clamp]═══[Detour 300,365]═══[Detour 520,365]═══╗ (dry/dark stub)
  SUPPLY MAIN (12mm OD)       │    ▲             │    ▲        ║   ▲
  (bright red)                ▼    │             ▼    │        ║  [03_valve] CLOSED
                         Lung Small     [Pulse #2]  Lung Big   ║  (715,290)
                         (400,470)      (585,480)   (710,440)  ║
                                                               ║ [07_return_bend_guide]
  (70,391)                                                     ║ (875,378) R=24mm U-loop
  [End Barb]═══[Clamp]═══[Clamp]════════════[Clamp]════════════╝
  RETURN MAIN (12mm OD, darker/tinted return)
      │
      ▼ (through 04_bulkhead_body at ~(150,460) into rear lower-left wet bay)
  ──────────────────────────────────────────────────────────────────────────────
  [06_drip_gutter_segment x4 (X=160..760, sloped 1.8° → left)] ──► [06_drip_sump_window]
                                                                    (185,480) WHITE SPONGE
                                                                    ▲
REAR SERVICE CAVITY (30 mm) — WET ZONE LOWER-LEFT (150,460), ELECTRONICS UPPER-RIGHT!
================================================================================
  Bulkhead Return ──► [05_reservoir_body] (42 mL header/de-aerator, HIGH point)
                            │ (lower outlet, bubble-free)
                            ▼
                      [05_drain_body] (LOW point, capped + tethered)
                            │
                            ▼
                  ┌─── [04_pump_cradle on 4x TPU grommets] ───┐
                  │         Kamoer KPHM100 / 12V Pump         │
                  └───► Bulkhead Supply ──► (70,365) Supply   │
                  ┌─── [06_pump_drip_tray + 27mm shield] ─────┘
                  │     (optional Adafruit leak sensor)
                  └──── 4 mm weep tube ──► [06_drip_sump_window] (visible front!)
```

---

## 5. Step-by-Step Assembly Order

1. **Dry-fit & deburr all printed threads:** Test-screw `03_valve_stem` into `03_valve_bonnet`, `04_bulkhead_nut` onto `04_bulkhead_body`, and `05_fill_bleed_cap` / `05_drain_cap` onto their bodies. Cycle each thread 3–4 times with a tiny smear of silicone grease until smooth.
2. **Cut & chamfer acrylic mains (W2 §2.2):** Mask cut lines, cut with 32 TPI hacksaw in a mitre jig, deburr ID/OD, sand ends flat (240→400 grit), chamfer OD slightly, flush all swarf with water (**never use alcohol/acetone on acrylic**).
3. **Assemble Throat Valve (`03_valve_*`):** Seat `03_valve_diaphragm_tpu` on `03_valve_body` raised bead, bolt `03_valve_bonnet` down with 4× M3×16 mm bolts in a cross pattern, thread `03_valve_stem` in until finger-firm on diaphragm (CLOSED), press `03_valve_handwheel` onto 5 mm square tang, lock with M3×10 mm screw.
4. **Assemble Header Reservoir (`05_reservoir_*`):** Seat `05_reservoir_gasket_tpu`, bolt `05_reservoir_lid` with 6× M3×12 mm bolts (cross pattern), install `05_fill_bleed_gasket_tpu` inside `05_fill_bleed_cap`.
5. **Pre-assemble Pipe Highway on Bench:** Slide `02_junction_gland_collar` + `02_junction_tpu_seal` onto each 12 mm acrylic pipe end, lubricate two `12×2 mm` silicone O-rings with food-grade silicone grease inside each junction socket, push acrylic pipe 15 mm home to internal stop, and tighten the 2× M3×16 mm gland bolts evenly.
6. **Attach 4 mm Silicone Organic Tubing:** Warm tube tips in hot tap water (~60 °C) for 10 seconds if tight, push fully over all 3 barb tiers until seated against the octagonal collar, and tighten a **mini stainless jubilee clip (8–12 mm)** squarely in the recessed jubilee land.
7. **Bench Pressure / Tightness Test (§6) — DO NOT MOUNT IN FRAME YET!**
8. **Mount Rear Wet Zone & Bulkheads:** Drill 14 mm holes in MDF at bulkhead positions (`~(150, 460)` lower-left wet bay), install `04_bulkhead_body` with `04_bulkhead_gasket_tpu` on **both** faces of MDF + `04_bulkhead_nut`. Mount `04_pump_cradle` via 4× `04_pump_grommet_tpu` + M4 bolts with wide washers. Mount `06_pump_drip_tray` directly underneath with its 27 mm splash shield facing the electronics bay (clears 30 mm rear cavity), and run its 4 mm weep tube forward to `06_drip_sump_window`.
9. **Mount Front Pipe Highway, Pulse Chambers & Drip Gutters:** Bolt `01_clamp_dual_base` every 100–150 mm using a straightedge/level, snap `01_clamp_gasket_tpu` onto mains, slide `01_clamp_dual_cap` on, secure with M3×20 mm bolts (or stainless socket-head cap screws). Mount the two `07_pulse_housing_petg` + compliant aneurysm domes at `(215, 342)` (Heart Splice) and `(585, 480)` (Lung Splice) and snap the right-end return loop into `07_return_bend_guide_petg` at `(875, 378)`. Chain 4× `06_drip_gutter_segment` (`X=160..760`, clearing Crossed-Out Eye `(110, 470)`) + `06_drip_gutter_endcap` sloping down into `06_drip_sump_window` at `(185, 480)`, and slide in `06_drip_sponge_carrier` loaded with a dry **white** cellulose/melamine sponge.

---

## 6. Mandatory Pressure / Tightness Test (BEFORE Final Fluid!)

**Never fill an untested loop with red coolant inside the finished frame.**

1. **Lay the assembled loop flat on a workbench** over dry white paper towels (one towel under every junction, valve, bulkhead, reservoir, and pump head).
2. **Mix test fluid:** 300 mL **distilled/tap water + 5 drops blue or green food dye** (cheap, washes off bench easily, high contrast on white paper).
3. **Static 24-hour head test:** Fill loop via `05_fill_bleed_body` / reservoir until full, cap tightly, and leave undisturbed for **24 hours**. Inspect every paper towel under bright light for any coloured spot.
4. **Low-pressure 0.3 bar syringe proof test:** Attach a 20–50 mL syringe to `05_fill_bleed_body` (with throat valve CLOSED and loop capped). Gently compress the plunger to **~20–25% air compression** (~0.25–0.30 bar gauge — **do not exceed 0.5 bar!**) and hold 15 minutes. Verify zero drips at all O-ring glands, barbed joints, reservoir lid, and throat valve downstream port.
5. **4-hour dynamic pump run:** Power the peristaltic pump at max fear-state PWM for **4 continuous hours** on the bench. Verify:
   - Zero weeping on any paper towel.
   - Zero tube walk-off on pump outlet barbs.
   - Acceptable acoustic noise at 1 m in a quiet room (check TPU isolation).
6. **Drain & flush:** Open `05_drain_cap`, attach spare 4 mm drain hose to the internal drain barb into a cup, drain dye water, flush once with plain distilled water, and drain completely.

---

## 7. Final Fill & Air-Bleed Procedure

1. Mount tested loop into frame; confirm all electronics are powered **OFF** and covered during filling.
2. Unscrew `05_fill_bleed_cap` on `05_reservoir_body` (and loosen `05_fill_bleed_body` cap 1 turn to expose the bleed-relief vent slot).
3. Draw **Thermaltake T1000 Red** coolant into a 50 mL syringe and slowly fill the header reservoir.
4. Jog the peristaltic pump at **30–40% PWM** in 5-second bursts while topping up the reservoir (never let the pump run dry for >10 s).
5. Watch the front `05_fill_bleed_body` vent slot: as soon as solid bubble-free red fluid reaches the slot, snug the front fill/bleed cap tight.
6. **Burp trapped air:** Gently tilt the frame ±15° left/right and lightly tap the 12 mm acrylic mains with a knuckle to dislodge bubbles toward the rear header reservoir.
7. Run pump at fear-state speed for **15 minutes** with reservoir cap loose 1 turn so micro-bubbles vent into the headspace.
8. Top up reservoir to **~75% full** (leaving **~10 mL air cushion** at top for thermal expansion!), screw cap firm hand-tight, and verify the white tell-tale sponge in `06_drip_sump_window` is bone dry.

---

## 8. Torque & Clamp Specifications

| Fastener / Clamp | Target Tightness | Practical Beginner Rule |
|---|---|---|
| Mini stainless jubilee clips (8–12 mm on 4 mm PETG barbs) | **0.4–0.6 N·m** | Tighten until hose just indents slightly, then **+1/4 turn max**. Over-torquing will crush/crack a PETG barb! |
| `01_clamp_thumbscrew_m3` (pipe highway clamps) | **Hand-snug** | Tighten until TPU gasket lightly grips acrylic pipe (no sliding by hand). Never bow the cap. |
| `02_junction_gland_collar` (2× M3×16 mm) | **0.3–0.5 N·m** | Alternate left/right bolts 1/2 turn at a time until collar sits ~1 mm proud of flange face. |
| `03_valve_bonnet` (4× M3×16 mm) & `05_reservoir_lid` (6× M3×12 mm) | **0.4–0.5 N·m** | Cross-pattern tightening until TPU gasket compresses ~0.3 mm evenly all around. |
| `04_bulkhead_nut` (M14×2.0 printed hex nut) | **Firm hand-tight + 1/8 turn** | Use fingers or gentle spanner; compress TPU washers ~0.3 mm against MDF. |
| `04_pump_cradle` M4 mounting bolts (into TPU grommets) | **Snug only** | Stop as soon as washer seats on TPU flange — crushing the grommet defeats vibration isolation! |
| `05_fill_bleed_cap` / `05_drain_cap` (knurled) | **Firm finger-tight** | Zero tools required; TPU disc seals cleanly at finger torque. |

---

## 9. Service Schedule

| Interval | Action |
|---|---|
| **Weekly (5 sec)** | Glance at the **white tell-tale sponge** in `06_drip_sump_window`. Any pink/red tint = immediate leak investigation before it can spread. |
| **Monthly** | Check fluid level in `05_reservoir_body` (or via fill port). Top up 2–5 mL distilled water / T1000 if silicone-wall evaporation lowered the level. |
| **Every 3 months** | Inspect peristaltic pump roller tube for flat-spotting or thinning; verify rear `06_pump_drip_tray` is dry; wipe any dust from acrylic mains with **water + mild soap only** (never alcohol!). |
| **Every 6–12 months** | Drain loop via `05_drain_body` into a cup, flush once with distilled water, refill with fresh Thermaltake T1000 Red (replenishes biostatic PG/inhibitors), and **replace peristaltic pump head tube** (preventive maintenance before fatigue split). |

---

## 10. Honesty Register (What Is Verified vs Untested)

- **DIGITALLY VALIDATED:** All 37 STL and 3MF files generated via `manifold3d` and independently verified with `trimesh` (`validation_report.json`): 37/37 watertight, consistent winding, positive enclosed volume, single connected body (`body_count == 1`), and within Bambu Lab A1 Mini `180 × 180 × 180 mm` build volume.
- **NEEDS PRINT TEST (First-Article Coupon Before Full Print):**
  1. Print **1× `05_fill_bleed_body` + `05_fill_bleed_cap`** to verify `THREAD_CLEARANCE = 0.40 mm` on your specific PETG spool.
  2. Print **1× `02_junction_end_barb` + `02_junction_gland_collar` + `02_junction_tpu_seal`** to verify `12.35 mm` acrylic pipe slip-fit and 4 mm silicone barb interference.
  3. Print **2× `06_drip_gutter_segment`** short test ends to verify `0.30 mm` dovetail/lap clearance.
- **NEEDS PHYSICAL PRESSURE TEST:**
  - Actual watertightness of FDM PETG fluid chambers and `03_valve_*` TPU diaphragm shutoff at 0.3 bar is **plausible engineering but physically untested** until the §6 24-hour water+dye bench test passes.
  - Exact Kamoer KPHM100 dimensions (~79×42.5×42.5 mm) are **UNVERIFIED** (per W2); measure the physical pump before cutting the MDF board slot.

---

## 11. W29 Pipe Integration & 4 mm Capillary Vessel Network

To prevent the Pipe Highway from reading as two rigid plumbing bars bolted across a painting, W29 integrates the mains into the organism using existing W11 junction hardware (`02_junction_tee_detour`, `02_junction_tee_straight`, brass barbs + stainless jubilee clips) plus ~3.2 m of 4 mm ID × 6 mm OD clear silicone capillary tubing:

### 11.1 Interrupted Routing (4 Dives Behind Cover Plates & Flesh)
1. **Left Dive (`x = 68–138 mm`):** Supply & return mains dive behind the lower flange of `CP-1` steel cover plate and a left-edge adipose compression collar, re-emerging cleanly into the pulse chamber at `x = 155`.
2. **Flesh-Swallow Crossing (`x = 235–290 mm`):** Flesh patch `P-d` and pulled fascia tendons grow directly OVER both bare mains, crushing `STATIC_01_jammed_flesh` beneath.
3. **Bellows Shroud Dive (`x = 548–625 mm`):** `CP-2` stepped cutaway steel shroud bridges over both bare mains on P2 standoffs (`z ≈ +33 mm`), notched clear of the `(520, 365)` lung-big junction tee.
4. **Right Aperture Dive (`x = 745–815 mm`):** `CP-3` lower steel flange and a dark fascia tendon swallow both mains before they re-emerge into the right-end 180° return bend (`07_return_bend_guide_petg` at `x = 865`).

### 11.2 Capillary Vessel Network (4 mm ID × 6 mm OD Silicone)
- **Live Series Detours (active pumped fluid):** Heart base feed/return `(155, 365) / (190, 391)` → Small Lung `(300, 365) / (430, 391)` → Big Lung `(520, 365) / (650, 391)`.
- **Sealed Static Visual Capillary Web (pre-filled dark oxblood / venous-tinted silicone, crimped/plugged at barb stubs — zero pump head-loss or parallel flow-split risk!):**
  - **Bottom-Edge Return Arc (`y = 540–590`):** `P-c` `(80, 565)` → W29 Inline Needle Valve `(225, 542)` → under Small Lung `(370, 555)` → arching above Rd-03D radar keep-out `(457, 580)` → Tumbling Counter `(588, 542)` → `P-b` `(680, 535)` → bottom-right corner `(845, 565)` → return main `(865, 391)`.
  - **Left-Edge Ascending Capillaries (`x = 30–65`):** `P-c` `(65, 540)` behind `CP-1` → hugging left frame wall past ribcage spine `(35, 240)` → M4 worm cluster `(75, 110)` & `P-e`.
  - **Top-Edge Capillary Arc (`y = 40–95`):** `P-e` `(120, 65)` → above Heart `(230, 85)` → `P-a` / Dominant Eye `(370, 75)` → upper Flywheel zone `(555, 85)` → top-right M3 cluster `(740, 75)` → severed Throat stub `(845, 145)`.
  - **Upper-Center Feed (`x = 450, y = 365`):** Branch off supply main climbing behind `CP-2` toward Dominant Eye `(370, 140)` & `P-a`.
- *Hydraulics integrity rule:* Only the Heart + Small Lung + Big Lung detours carry live pumped series flow (`research/fluids.md` §1.1); all secondary capillary arcs and the `CLOSED` throat valve branch are static-filled visual capillaries so total pumped volume stays small (~85–110 mL) and no air-lock/parallel-branch stagnation occurs.
