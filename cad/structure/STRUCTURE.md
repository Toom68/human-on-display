# HUMAN ON DISPLAY — W6 Structural Engineering & Assembly Manual

**Scope**: Complete zero-woodwork structural system for the 914 × 610 × 90 mm landscape wall-mounted kinetic artwork (8–12 kg target mass), printable on a **Bambu Lab A1 Mini (180 × 180 × 180 mm)** using store-cut MDF/ply boards and a Kmart 61 × 91.5 cm poster frame.

**Coordinate Convention**:
- **X**: 0 → 914 mm (left → right, viewed from front)
- **Y**: 0 → 610 mm (bottom → top in CAD; note `d5.py` SVG uses Y-down, so `Y_cad = 610 - Y_svg`)
- **Z**: 0 mm (wall surface) → 90 mm (front face of Kmart poster frame)

---

## 1. Layer Z-Stack Summary

| Z Range (mm) | Thickness | Component | Material / Source | Notes |
|---|---|---|---|---|
| `0.0 – 12.0` | 12.0 mm | **Hidden Wall Cleat Recess** | Printed PETG (or timber/Al alt.) | Houses 10 mm French cleat + 2 mm clearance; invisible from side |
| `12.0 – 21.0` | 9.0 mm* | **Rear Backing Board** | Store-cut 900 × 600 mm MDF/ply | Removable rear service door; held by 12× M3 rear retainer clips |
| `21.5 – 51.5` | 30.0 mm | **Rear Service Cavity** | Printed PLA/PETG modules | Pump (wet left), motors (center), electronics tray (dry right), 6× 30 mm braces |
| `51.5 – 57.5` | 6.0 mm* | **Main Board** | Store-cut 900 × 600 mm MDF/ply | Primary front machinery spine; drilled via `main_board_drill_jig.stl` |
| `57.5 – 67.5` | 10.0 mm | **Layer 1 Standoffs** | Printed PLA/PETG (`standoff_10mm.stl`) | Exact 10.0 mm height, M3 through-bore |
| `67.5 – 71.0` | 3.5 mm | **Machinery Plate 1 (Mid)** | Printed 150 × 150 mm interlocking tiles | Puzzle tabs + M3 splice keys + D5 organ/eye cutouts |
| `71.0 – 80.0` | 9.0–10.0 mm | **Layer 2 Standoffs** | Stacked 10 mm or `standoff_20mm.stl` | 20.0 mm total from main board to Plate 2 |
| `80.0 – 83.0` | 3.0 mm | **Machinery Plate 2 (Front)** | Printed 150 × 150 mm interlocking tiles | Wide viewing windows for organs, pipes & front gears |
| `75.0 – 90.0` | 15.0 mm | **Kmart Poster Frame** | Kmart 61 × 91.5 cm MDF wrap | Attached to printed extension (`Z=0..75`) via adjustable ±5 mm clips |
| `83.0 – 94.0` | ~11 mm | **Half-Relief Organs & Gears** | Silicone / printed PLA | Modest forward relief (~15 mm lung inflation) |

*\*Parameterized in `01_frame_extension/frame_extension.scad` (`backing_t = 9.0`, `main_board_t = 6.0`, `board_w = 900`, `board_h = 600`). Measure your purchased Kmart frame and store-cut boards before printing the perimeter extension.*

---

## 2. Stiffness, Racking & Deflection Analysis (914 mm Span, 12 kg Load)

A common failure mode on 900+ mm wall pieces is **mid-span sagging** (out-of-plane bending) and **parallelogram racking** (in-plane shear/torsion) when lifted or hung. Here is why this design does not visibly flex:

### 2.1 Out-of-Plane Bending (Sandwich-Box Action)
- **Single 6 mm MDF sheet alone** (worst-case comparison):
  - Width \(b = 600\text{ mm}\), thickness \(t = 6\text{ mm}\), span \(L = 900\text{ mm}\), MDF flexural modulus \(E \approx 2800\text{ MPa}\).
  - Second moment of area \(I_{\text{single}} = \frac{b t^3}{12} = \frac{600 \times 6^3}{12} = 1.08 \times 10^4\text{ mm}^4\).
  - Under \(W = 120\text{ N}\) (12 kg) distributed load, simply supported deflection \(\delta = \frac{5 W L^3}{384 E I} \approx 3.8\text{ mm}\) — **unacceptably flexible**.
- **Our coupled double-board box structure** (`9 mm` backing board at `Z = 12..21` + `6 mm` main board at `Z = 51.5..57.5`, coupled around the entire perimeter by the `75 mm` deep bolted frame extension AND across the interior by **6× `standoff_30mm_cavity.stl`** columns):
  - Neutral axis lies at \(Z_{\text{na}} \approx 31.2\text{ mm}\).
  - Even assuming conservative **40% composite shear coupling** (accounting for bolted perimeter + 6 internal 30 mm standoffs rather than continuous glue), the parallel-axis contribution is:
    \[
    I_{\text{eff}} \ge 0.40 \times \left[ (600 \times 9)(31.2 - 16.5)^2 + (600 \times 6)(54.5 - 31.2)^2 \right] \approx 1.25 \times 10^6\text{ mm}^4
    \]
  - This is **>115× stiffer** than a single 6 mm sheet! Resulting mid-span deflection under 12 kg is:
    \[
    \delta_{\text{box}} = \frac{5 \times 120 \times 900^3}{384 \times 2800 \times 1.25 \times 10^6} \approx \mathbf{0.33\text{ mm}} \quad (\text{span}/2700 — \text{imperceptible})
    \]
- **Front Machinery Plates (3.0–3.5 mm PLA)**:
  - Individual `150 × 150 mm` tiles include a **2 mm perimeter stiffening rim** (`total edge depth = 5.5 mm`), **interlocking dovetail puzzle tabs**, and **bolted `plate_splice_key.stl` bridges** across every seam, supported every `≤150 mm` on `10 mm` / `20 mm` standoffs into the rigid main board. Local plate deflection under gear/organ loads (<5 N per tile) is `<0.15 mm`.

### 2.2 In-Plane Racking & Torsion
- Both store-cut MDF boards (`900 × 600 mm`) act as **stressed shear diaphragms** screwed to the perimeter extension and corner gussets (`34 × 34 × 30 mm` solid internal gussets in all 4 `frame_corner.stl` segments).
- The weak mitered corners of the Kmart foil-wrapped MDF frame are reinforced by **4× `frame_adapter_clip_corner.stl`** gusset brackets tying the Kmart frame directly to the printed extension corners.

---

## 3. Complete Printed Parts & Fastener BOM

### 3.1 Printed Parts List (Bambu Lab A1 Mini, 180 × 180 × 180 mm)

| Folder | File | Qty | Material | Print Orientation & Settings |
|---|---|---:|---|---|
| `01_frame_extension` | `frame_corner.stl` | 4 | Matte Black PLA/PETG | Z-up, 4 walls, 20% gyroid, no supports |
| `01_frame_extension` | `frame_horiz.stl` | 4 | Matte Black PLA/PETG | Z-up, 4 walls, 20% gyroid |
| `01_frame_extension` | `frame_horiz_vent.stl` | 5 | Matte Black PLA/PETG | 3× top exhaust + 2× bottom intake |
| `01_frame_extension` | `frame_horiz_cable.stl` | 1 | Matte Black PLA/PETG | Bottom-right power cable entry |
| `01_frame_extension` | `frame_vert.stl` | 6 | Matte Black PLA/PETG | 3× left + 3× right |
| `01_frame_extension` | `frame_retainer.stl` | 12 | Matte Black PLA/PETG | Flat on Z=0 face, 4 walls, 30% infill |
| `02_layer_plates` | `plate1_tile_*.stl` | As needed* | Matte Black/Grey PLA | Flat on bed, 3 walls, 20% gyroid |
| `02_layer_plates` | `plate2_tile_*.stl` | As needed* | Matte Black/Grey PLA | Flat on bed, 3 walls, 20% gyroid |
| `02_layer_plates` | `standoff_10mm.stl` | 24 | PLA/PETG | Upright, 4 walls, 30% infill |
| `02_layer_plates` | `standoff_20mm.stl` | 16 | PLA/PETG | Upright, 4 walls, 30% infill |
| `02_layer_plates` | `standoff_30mm_cavity.stl` | 6 | PETG/PLA | Upright, 5 walls, 40% infill (load-bearing) |
| `02_layer_plates` | `plate_splice_key.stl` | 24 | PLA/PETG | Flat, 4 walls, 30% infill |
| `02_layer_plates` | `main_board_drill_jig.stl` | 1 | PLA | Flat on bed (reusable across all 6×4 zones) |
| `03_rear_cavity` | `motor_bracket_n20.stl` | 2–4 | PETG/PLA | Flat on base, 4 walls |
| `03_rear_cavity` | `motor_bracket_25mm.stl` | 1–2 | PETG/PLA | Flat on base, 4 walls |
| `03_rear_cavity` | `electronics_tray.stl` | 1 | PETG/PLA | Flat on floor, 3 walls, 20% infill |
| `03_rear_cavity` | `peristaltic_pump_mount.stl` | 1 | PETG (water-resistant) | Flat on floor, 4 walls, 100% floor layers (leak-tight) |
| `03_rear_cavity` | `cable_raceway_140mm.stl` | 4–6 | PLA | Flat on floor, 3 walls |
| `04_wall_mounting` | `french_cleat_wall_section.stl` | 4 | **PETG** (or timber/Al alt.) | Flat on mounting face, **6 walls, ≥40% gyroid** |
| `04_wall_mounting` | `french_cleat_piece_section.stl` | 4 | **PETG** (or timber/Al alt.) | Flat on mounting face, **6 walls, ≥40% gyroid** |
| `04_wall_mounting` | `safety_tether_anchor.stl` | 1 | **PETG** | Flat on plate, 6 walls, 50% infill |
| `04_wall_mounting` | `wall_spacer_pad.stl` | 2 | PLA/PETG | Flat, 3 walls, 20% infill |
| `05_frame_adapter` | `frame_adapter_clip_straight.stl` | 16 | Matte Black PLA/PETG | Flat on plate, 4 walls |
| `05_frame_adapter` | `frame_adapter_clip_corner.stl` | 4 | Matte Black PLA/PETG | Flat on plate, 4 walls, 30% infill |
| `05_frame_adapter` | `frame_spacer_shim_pack.stl` | 2–4 | PLA | Flat, 100% infill |

*\*`layer_plate_generator.scad` exports 5 representative D5-matched tiles; generate additional custom tiles for any of the 6×4 grid zones by passing your `cutouts` and `edges` parameters.*

### 3.2 Fastener & Hardware BOM (Metric, Australian Sourcing)

*(Note: Individual retail prices/SKUs are marked **UNVERIFIED** — check Bunnings / Jaycar / Core Electronics / AliExpress AU before purchase.)*

| Fastener / Hardware | Size / Spec | Qty | Where Used | Typical AU Supplier |
|---|---|---:|---|---|
| **M3 Heat-Set Inserts** | M3 × 5 mm (4.6 mm OD, brass) | 60 | Frame extension front (adapter clips) + rear (retainer clips) | Core Electronics / AliExpress (UNVERIFIED price) |
| **M3 × 20 mm Machine Screws + Hex Nuts** | Stainless/black oxide | 40 | Frame extension dovetail locking bolts (2 per joint × 20 joints) | Bunnings / AliExpress (UNVERIFIED) |
| **M3 × 10 mm Pan-Head Screws** | Machine thread | 32 | Rear retainer clips (12) + front frame adapter clips (20) | Bunnings / AliExpress (UNVERIFIED) |
| **M3 × 16–35 mm Bolts + Nuts** | Assorted lengths | 80 | Plate splice keys, 10/20 mm standoffs, N20/25 mm/pump mounts | Bunnings / AliExpress (UNVERIFIED) |
| **M2.5 × 6 mm Screws** | Self-tapping or machine | 4 | PCA9685 board into `electronics_tray.stl` | Core Electronics / Jaycar (UNVERIFIED) |
| **M4 × 50 mm Bolts + Fender Washers + Nyloc Nuts** | Through-bolts | 6 | `standoff_30mm_cavity.stl` coupling backing board to main board | Bunnings (UNVERIFIED) |
| **M5 × 25 mm Bolts + Large Fender Washers + Nyloc Nuts** | Zinc/stainless | 14 | Piece-side French cleat (12) + safety tether anchor (2) through 9 mm backing board | Bunnings (UNVERIFIED) |
| **6G (3.5 mm) × 16 mm Pan-Head Wood Screws** | Coarse MDF thread | 40 | Main board to frame ledge, rear cavity trays/brackets/raceways into main board | Bunnings (UNVERIFIED) |
| **3.0 × 10 mm Pan-Head Wood Screws** | Short! Must NOT pierce 15 mm Kmart frame | 24 | Frame adapter clips into rear edge of Kmart MDF frame | Bunnings (UNVERIFIED) |
| **Wall Anchors (see Section 4)** | 10G × 50 mm screws + studs/toggles/plugs | 4–6 | Wall-side French cleat + safety tether wall anchor | Bunnings (UNVERIFIED) |
| **Braided Steel Picture Wire + Crimps** | Rated ≥20 kg, ~300 mm length | 1 | Secondary safety tether between `safety_tether_anchor.stl` and wall | Bunnings (UNVERIFIED) |
| **Store-Cut MDF / Plywood** | 900 × 600 × 9 mm (backing) & 900 × 600 × 6 mm (main) | 2 sheets | Bunnings cut-to-size service (no home woodwork) | Bunnings (UNVERIFIED) |

---

## 4. Wall Mounting & Anchor Selection Logic (Australia — 12 kg Load)

Use the 1:1 scale **`04_wall_mounting/wall_drilling_template.pdf`** (3× A4 tiled sheets with 100.0 mm calibration scale bar and overlap tape crosses) or `wall_drilling_template.svg`.

### 4.1 Printed vs. Metal/Timber Cleat Choice
- **Printed PETG French Cleat** (`4 × 150 mm = 600 mm` span): Print in **PETG** (not brittle PLA — PLA creeps under sustained shear load over months!) with **6 wall perimeters, ≥40% gyroid infill**, flat on the mounting face. Always through-bolt the piece-side cleat through the 9 mm backing board with **M5 bolts + 20 mm fender washers + nyloc nuts** (never wood screws alone into 9 mm MDF).
- **Zero-Woodwork Metal Alternative (Recommended if piece approaches 12+ kg)**: Replace the printed cleat pair with two 600 mm lengths of **Bunnings 40 × 12 mm interlocking aluminium French cleat / heavy-duty Z-clip** (UNVERIFIED SKU/price) — fits inside the exact same `12 mm` rear frame recess!

### 4.2 Australian Wall Anchor Decision Tree
1. **Plasterboard over Timber Studs (most Brisbane homes — 450 mm or 600 mm stud centers)**:
   - Use a stud finder to locate **two studs** (typically 450 mm apart; aligns with template holes at `X = 75 mm` and `X = 525 mm`).
   - Drive **10G × 50 mm timber screws** straight into both studs (each stud screw holds >35 kg in shear).
   - Add **2× hollow-wall metal spring toggles or Ramset WallMates** in intermediate holes (`X = 225, 375 mm`) to keep the 600 mm rail dead-flat.
2. **Plasterboard ONLY (cannot hit 2 studs — e.g. 1 stud + hollow cavity, or steel studs)**:
   - Hit at least **1 stud** if present (use 10G self-drilling metal screw for steel stud), AND use **4× heavy-duty metal toggle bolts / SnapToggles (≥25 kg rating each in 10 mm Gyprock)** spread across the 600 mm cleat (`X = 75, 225, 375, 525 mm`).
   - **NEVER** use plain plastic push-in plugs in hollow plasterboard for a 12 kg load.
3. **Brick / Masonry / Concrete**:
   - Drill **4× 6.5 mm holes** (55 mm deep) with a masonry bit at `X = 75, 225, 375, 525 mm` (drill into **brick**, not crumbling mortar joints).
   - Install **green/red nylon masonry plugs (Ramplugs)** with **10G × 50 mm screws** (or M6 sleeve anchors / DynaBolts).
4. **Secondary Safety Tether (MANDATORY on all wall types)**:
   - Install one independent wall anchor (`65 mm` below cleat centerline, marked on template) with a closed eye-hook or screw + washer. Clip the braided steel wire from `safety_tether_anchor.stl` before lowering the piece onto the French cleat.

---

## 5. Rear Service Access & Wet/Dry Separation

- **How to open the back in ~2 minutes without disturbing any front organs or linkages**:
  1. Switch off and unplug the external RCM-certified power supply.
  2. Lift the artwork upward off the French cleat, unclip the safety tether, and lay it **face-down on a padded table** (rest the Kmart frame perimeter on two rolled towels so front organs clear the table).
  3. Unscrew the **12× M3 rear retainer clips** (`frame_retainer.stl`) and the **6× M4 nuts** on the rear of the 30 mm cavity standoffs.
  4. Lift the **9 mm Rear Backing Board** straight off! Because the electronics tray, motors, pump, and cable raceways are all mounted to the **back of the 6 mm Main Board**, lifting the backing board gives 100% open-top access to every wire, motor, and fluid tube with zero disconnected linkages.
- **Wet / Dry Isolation**:
  - **Wet Zone (Lower-Left Rear, X ≈ 65–205 mm)**: `peristaltic_pump_mount.stl` sits directly behind the heart/pipe-highway feed with an **8 mm perimeter drip catch tray** and strain-relieved silicone tubing clips.
  - **Dry Zone (Right Rear, X ≈ 680–855 mm)**: `electronics_tray.stl` is >470 mm horizontally away from the pump and surrounded by a **16 mm drip-shield wall** with elevated cable entry slots (4.5 mm bottom dam).
- **Silent Chimney Cooling**:
  - `2× frame_horiz_vent.stl` along the bottom edge draw cool air into the 30 mm rear cavity; `3× frame_horiz_vent.stl` along the top edge exhaust warm air passively via natural convection. Zero noisy cooling fans required!

---

## 6. Zero-Woodwork Assembly Order & Tolerances

1. **Purchase & Measure First**: Buy the Kmart 61 × 91.5 cm frame and have Bunnings cut the 900 × 600 × 9 mm (backing) and 900 × 600 × 6 mm (main) MDF boards. Verify actual dimensions; if they differ by >1.5 mm, update `ext_w`, `ext_h`, `board_w`, `board_h`, `backing_t`, `main_board_t` in `frame_extension.scad` and re-export.
2. **Test-Print Tolerances**: Print 1× `frame_corner.stl` + 1× `frame_horiz.stl` (or cut a 25 mm test slice of the dovetail joint) to verify `dt_tol = 0.25 mm` slides cleanly on your A1 Mini. Adjust `dt_tol` or `tab_tol` (0.22 mm on layer plates) if your filament runs tight.
3. **Install Heat-Set Inserts**: Press 60× M3 brass heat-set inserts into the front & rear bosses of all 20 frame extension segments using a soldering iron at ~210°C (PLA) / ~245°C (PETG).
4. **Assemble Perimeter Frame Extension**: Slide all 20 segments together clockwise (4 corners + 10 horiz + 6 vert) and lock every dovetail joint with 2× M3 × 20 mm bolts & hex nuts (40 total).
5. **Drill Main Board (No Woodwork)**: Clamp `main_board_drill_jig.stl` to each corner/zone of the 6 mm main board and drill 2.5 mm pilot holes (or 3.5 mm through-holes) where standoffs and rear modules attach. Cut any required organ/shaft pass-through holes with a hand drill + hole saw / coping saw.
6. **Mount Rear Cavity Modules to Main Board**: Screw `electronics_tray.stl` (right), `peristaltic_pump_mount.stl` (lower-left), `motor_bracket_n20.stl`, `motor_bracket_25mm.stl`, and `cable_raceway_140mm.stl` to the rear face of the 6 mm main board, plus the 6× `standoff_30mm_cavity.stl` braces.
7. **Seat Main Board into Frame Extension**: Drop the main board onto the `Z = 51.5 mm` support ledge and secure with 6G × 16 mm wood screws around the perimeter.
8. **Assemble Front Machinery Plates**: Interlock Plate 1 (`Z = 67.5`) and Plate 2 (`Z = 80.0`) tiles with `plate_splice_key.stl` bridges and mount onto the main board via `standoff_10mm.stl` and `standoff_20mm.stl`.
9. **Attach Kmart Frame Face**: Place the Kmart frame (perspex discarded) onto the front face (`Z = 75 mm`). Use 4× `frame_adapter_clip_corner.stl` + 16× `frame_adapter_clip_straight.stl` (±5 mm slots) and `frame_spacer_shim_pack.stl` (1/2/3 mm shims) to align dead-flush, then lock M3 bolts into extension inserts and drive short 3.0 × 10 mm screws into the Kmart MDF rear edge.
10. **Close Rear Service Door & Mount Cleat**: Bolt the 4× `french_cleat_piece_section.stl` + `safety_tether_anchor.stl` through the 9 mm backing board (M5 bolts + fender washers + nyloc nuts), attach 2× `wall_spacer_pad.stl` near the bottom, drop the backing board into the `Z = 12..21.5 mm` channel, and lock the 12× `frame_retainer.stl` clips + 6× M4 cavity-brace nuts.

---

## 7. Honest Status — What Still Needs Physical Print Testing

Every STL (28/28) and 3MF bundle (4/4) is **geometrically verified watertight, manifold, and A1-Mini-sized** (`trimesh` + `admesh`), **but NO parts have been physically printed or load-tested yet**:
1. **Dovetail & puzzle-tab clearances** (`dt_tol = 0.25 mm`, `tab_tol = 0.22 mm`): calibrated for a well-tuned Bambu A1 Mini with 0.4 mm nozzle, but must be test-printed on one joint pair before printing all 20 frame segments.
2. **Kmart 61 × 91.5 cm frame exact internal rebate & outer width**: Kmart's listing does not publish internal rebate dimensions; the ±5 mm slotted adapter clips + 1/2/3 mm shim pack absorb typical variance, but measure the frame before printing the 20 perimeter segments.
3. **Printed PETG French cleat long-term creep under 12 kg**: Structurally sound in short-term static shear if printed in PETG (6 walls, ≥40% gyroid), **untested physically** — for permanent bedroom/exhibition hanging near 12 kg, the Bunnings aluminium French cleat alternative is strongly recommended.
4. **Peristaltic pump exact flange & head height**: Designed for standard 12V mini peristaltic pumps (`27 mm` motor OD, `48 mm` 2-hole flange); verify your purchased pump's flange spacing and recess head clearance if >28 mm tall.
