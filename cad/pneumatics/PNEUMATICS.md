# HUMAN ON DISPLAY — Pneumatics & Voice Machinery CAD Package (Worker W9 + W23 Reconciled)

**Status:** `DIGITALLY VALIDATED` (all 18 printable STLs + 2 reference assemblies verified watertight/manifold via `manifold3d` + `trimesh`, all printable parts fit Bambu Lab A1 Mini `180 x 180 x 180 mm`).  
**Physical status:** `NEEDS PRINT TEST` / `NEEDS PHYSICAL TEST` — no parts have been printed or bench-tested yet.

---

## 1. System Overview & Canonical Board Coordinates (Y-Down, W23 Reconciled)

Origin is **top-left of the 914 x 610 mm landscape backing board** (`+X` right, `+Y` down, `+Z` forward off the Main Board front face) per `docs/INTEGRATION.md`.

**W23 Duplicate & Conflict Resolutions Applied:**
- **Bellows Crank Gear Standardized (`m=2.0 Z=30 / Z=15`):** W5's duplicate `M2_01_bellows_crank` was deleted; W9 owns the dedicated 12 V lung gearmotor crank drive (`A04_crank_drive_gear_m2_30t_petg.stl` + `A05_motor_pinion_m2_15t_petg.stl`), standardized to `m=2.0` (`Z=30 / Z=15`, exact pitch Ø60 / Ø30 mm, `CD = 45.15 mm`, opposite `+/-20 deg` herringbone helix) to match the W5 gear field while preserving the exact 2:1 ratio and 44 mm stroke. Fitted with the W23 R3-B9 slip-clutch hub (`slip_clutch_flange_6mmD.stl`).
- **Duplicate Artery Valve Deleted (`B08`):** W9's duplicate pipe-saddle valve body (`B08_artery_valve_wheel_petg.stl` & `ASM_artery_valve_complete.stl`) was deleted in favor of **W11's superior sealing silicone-diaphragm valve** (`03_valve_*` at `(715, 290)`). W9's 6-spoke scalloped industrial handwheel is retained standalone (`B08_alt_scalloped_handwheel_for_W11_petg.stl`, 4.1 mm M4 stem bore) as an optional aesthetic drop-in wheel for W11's valve.

| Subsystem | Canonical Board Center `(X, Y)` Y-down | Z Envelope (mm) | Notes |
|---|---:|---:|---|
| Crank Drive Gear (`A04`, 30T, m2.0) | `(430, 280)` | `4 .. 24` | Sole canonical bellows crank (W5 duplicate removed); OD `64.0 mm`; R3-B9 slip clutch |
| Motor Pinion (`A05`, 15T, m2.0) | `(384.85, 280)` | `4 .. 22` | Meshes with `A04` at `CD = 45.15 mm` (2:1), driven by 12 V JGA25-370 (TB6612 Ch1) |
| Walking-Beam Rocker Pivot (`A06`) | `(492, 210)` | `9 .. 23` | `62 mm` left arm -> `X=430`; `62 mm` right arm -> `X=554` |
| Flat Lung Bellows Unit (`A01–A03`) | `(554, 280)` | `0 .. 28` | `X=525..635, Y=205..355` keep-out registered in W5 `layout_engine.py`; **recessed behind dark steel cutaway cover plate `CP-2`** (`docs/LAYOUT.md`) so only the black pleated diaphragm & steel crank rod are glimpsed |
| Airway Y-Manifold (`A08`) | `(554, 385)` | `4 .. 30` | Splits to Big Lung `(710, 440)` & Small Lung `(400, 470)` + sealed torn-trachea stub |
| Disconnected Voice Machine (`B01–B04`) | `(872, 260)` | `0 .. 32.1` | Beside exiled throat; W5 `MECH_voice_pulley` moved to `(818, 250)` right next to it; bolt pulleys/reed box directly to weathered steel plate `CP-3` or board (omit rounded `B01` tray); **real black rubber O-ring belt** replaces rigid printed `B05` |
| Throat Strain Collar (`B06–B07`) | `(855, 140)` | `-14 .. 42` | Front armor plates + rear-cavity 9g servo & eccentric cam |
| Optional Scalloped Handwheel (`B08`) | Mounts on W11 Valve `(715, 290)` | — | Standalone aesthetic wheel for W11 `03_valve_*` (duplicate W9 valve body deleted) |

---

## 2. Part A — Lung Drive System

![Part A Lung Drive Assembly](renders/ASM_lung_drive_views.png)

### 2.1 Orientation Choice: In-Plane Vertical Compression (`Y`-Axis)
The bellows compresses **vertically in the board plane (`Y`-axis)** rather than out-of-plane (`Z`-axis), driven by the crank gear via a pivoted walking-beam rocker:
1. **Fits the 25–30 mm machinery layer budget:** Bellows outer thickness is `28 mm` (`Z = 0..28 mm`, full assembly max `31 mm` at clevis pin), while achieving a full `44 mm` stroke along `Y`. An out-of-plane `Z`-bellows could never achieve `44 mm` stroke inside a `30 mm` depth layer.
2. **Maximum visual legibility:** Viewers looking straight at the wall piece immediately read the mechanical causation: *herringbone gears -> crank -> walking beam -> accordion pleats compressing -> tubing to lungs*.
3. **Zero binding / low side-load:** The walking-beam rocker (`L/r = 70/22 = 3.18`, max conrod obliquity `18.3 deg`) converts crank rotation into near-pure vertical force along two M4 stainless steel guide rods.

### 2.2 Displacement Math (Exact CAD-Verified)

#### Required Lung Inflation Volume
Model each half-relief silicone lung as a shallow clamped elliptical dome (`2a x 2b` footprint, forward inflation height `h = 15 mm`):
- **Realistic clamped-membrane deflection (elliptical paraboloid):** \(V_{\text{par}} = \frac{\pi}{2} a b h\)
- **Stiff-crown upper bound (half-ellipsoid cap):** \(V_{\text{ell}} = \frac{2\pi}{3} a b h\)

| Model | Footprint (mm) | Paraboloid Volume (`h=15 mm`) | Ellipsoid Upper Bound (`h=15 mm`) |
|---|---|---:|---:|
| Nominal single lung | `100 x 70` | `41.2 mL` | `55.0 mL` |
| **Two nominal lungs** | `2x (100 x 70)` | **`82.5 mL`** | **`110.0 mL`** |
| Asymmetric Big Lung `(710, 440)` | `110 x 75` | `48.6 mL` | `64.8 mL` |
| Asymmetric Small Lung `(400, 470)` | `90 x 65` | `34.5 mL` | `45.9 mL` |
| **Combined asymmetric pair** | `110x75 + 90x65` | **`83.1 mL`** | **`110.7 mL`** |

#### Pressure, Air Compressibility, Dead Volume & Leak Budget
- **Membrane inflation pressure** (\(\Delta P \approx \frac{4 E t h^3}{r_{\text{eff}}^4}\)):
  - Soft Shore 00-30 silicone (`E ~ 0.10 MPa`, `t = 1.5 mm`): \(\Delta P \approx 0.65\text{–}1.0\text{ kPa}\).
  - Stiffer Shore 10A silicone (`E ~ 0.35 MPa`, `t = 2.0 mm`): \(\Delta P \approx 3.0\text{–}3.5\text{ kPa}\) (conservative design worst-case).
- **Dead volume:** Compressed bellows cavity (`175.3 mL`) + manifold (`~6 mL`) + `~800 mm` of `6 mm` ID tubing (`22.6 mL`) = `~204 mL`.
- **Isothermal compression loss at worst-case `3.5 kPa`:** \((204 + 110) \times \frac{3.5}{101.3} \approx \mathbf{10.8\text{ mL}}\).
- **Slow-leak bleed during a `0.8 s` inhale** (at `~6 mL/s` tuned leak): **`~4.8 mL`**.
- **Required bellows swept volume:** `83.1 + 10.8 + 4.8 = 98.7 mL` (paraboloid) to `126.3 mL` (ellipsoid upper bound).

#### CAD-Verified Bellows Displacement (`A01_lung_bellows_tpu.stl`)
- **Geometry:** 7 accordion pleats, outer `150 x 28 mm` (cuff `152 x 30 mm`), pleat depth `6.0 mm` (inner `138 x 16 mm`), `1.2 mm` TPU 95A wall, extended length `108 mm`, compressed length `64 mm` (**stroke `S = 44.0 mm`**, crank radius `r_c = 22.0 mm`).
- **Overhang angle:** `42.9 deg` from vertical — prints **100% support-free** standing upright on the A1 Mini.
- **Exact `manifold3d` internal cavity volumes:**
  - Extended internal volume: **`297.57 mL`**
  - Compressed internal volume: **`175.34 mL`**
  - **Swept displacement:** **`122.23 mL`** (`A_eff = 27.78 cm^2`)
  - Margin: **1.47x** over paraboloid lung volume (`83.1 mL`), covers the full compliance + bleed budget with margin to spare.

---

### 2.3 Breathing-Cycle Shaping & Out-of-Phase Distribution

![Breathing Cycle & Torque Margin Plots](renders/engineering_plots.png)

1. **Fast inhale -> slow exhale -> pause** (firmware + pneumatic shaping):
   - **Inhale (`0..180 deg` crank):** Motor runs fast (`60–85%` PWM, `0.6–1.4 s`), compressing the bellows and driving air into both lungs faster than the slow-leak needle valve can bleed.
   - **Hold / Peak (`~180 deg`):** Brief `0.15–0.4 s` firmware dwell at bottom-dead-center.
   - **Slow Exhale (`180..360 deg`):** Motor returns slowly (`25–40%` PWM) while the **M6 adjustable slow-leak needle valve (`A09` in `A08`)** bleeds residual pressure smoothly to atmospheric, preventing vacuum-suck collapse of the silicone lungs and keeping baseline pressure drift-free over hours of operation.
   - **Pause (`0 deg`):** Variable `0.5–2.5 s` dwell (shortens to `<0.2 s` in `TENSE` state; freezes indefinitely during `STARTLE`).
2. **Natural out-of-phase lung breathing:**
   - The `A08` Y-manifold has a full-bore `6 mm` ID branch to the Big Lung and an **M5 phase-lag restrictor thumbscrew** intersecting the Small Lung branch. Turning the screw partially into the channel adds gentle laminar flow resistance, delaying Small Lung inflation by `~0.25–0.45 s` behind the Big Lung with zero extra motors.
3. **Torn-trachea integration:**
   - `A08` includes a third `10 mm` barbed stub angled upper-right toward `(640, 300)` that is **internally solid-plugged**. The organic trachea tube clamps onto this stub and runs toward the throat before terminating in a jagged torn end — visually unified with the real airway without leaking a single mL of air.

---

### 2.4 Crank Torque & Low-RPM Anti-Stall Margin

Peak axial load on the bellows platen during compression:
- **Pneumatic force** (\(F_p = \Delta P \cdot A_{\text{eff}}\)):
  - Nominal (`1.0 kPa`, Shore 00-30): `2.78 N`
  - Worst-case (`3.5 kPa`, Shore 10A): `9.72 N`
- **TPU 95A pleat elastic resistance** (`1.2 mm` wall, 7 pleats, conservative estimate — `NEEDS PHYSICAL TEST`): `4.5 N` nominal / `6.0 N` worst-case.
- **Dual M4 guide-rod + clevis friction** (PTFE-greased PETG on stainless rods, \(\mu \approx 0.12\)): `1.2–1.5 N`.
- **Total peak axial force:** `8.5 N` nominal / `17.2 N` worst-case.
- **Peak crank torque** (\(T = F \cdot r_c \cdot \sin\theta \cdot (1 + \frac{r_c}{L}\cos\theta)\), with `r_c = 0.022 m`, `L = 0.070 m`, occurring near \(\theta \approx 105^\circ\)):
  - Nominal peak torque: **`0.115 N·m`** (conservative 100%-force bound `0.187 N·m`)
  - Worst-case peak torque: **`0.220 N·m`** (conservative 100%-force bound `0.379 N·m`)

**Recommended Drive Motor (`UNVERIFIED` live listing — verify price/stock at Core Electronics / Jaycar / AliExpress before purchase):**
- **12V JGA25-370 DC metal-gear motor, 45–60 RPM rated** (`4 mm` D-shaft, typical rated torque `~0.40 N·m`, stall torque `~1.4 N·m`; est. A$12–20 — `UNVERIFIED`).
- Coupled via **2:1 herringbone reduction** (`A05` 15T -> `A04` 30T, `m=2.0`, 85% mesh efficiency):
  - Max crank speed: `22.5–30 RPM` (covers `TENSE` fast breathing up to 30 breaths/min).
  - Rated crank torque: **`0.68 N·m`** (**3.1x** worst-case peak `0.22 N·m`).
  - Available torque at **35% PWM slow irregular crawl**: **`~0.83 N·m`** (**3.8x** worst-case peak).
  - **Firmware anti-stall rule:** Whenever starting from a dead stop (after a `STARTLE` freeze or idle pause), apply a `20 ms` kick-start pulse at `60%` PWM before dropping to the target crawl PWM so static friction never stalls the crank.

---

### 2.5 Noise Mitigation (Hard Requirement)

| Noise Source | Engineering Mitigation Built Into CAD / Assembly |
|---|---|
| Air hiss at manifold/fittings | Oversized `10 mm` ID main port & `6 mm` ID lung branches keep peak air velocity `< 2.1 m/s` (laminar, inaudible). Multi-ribbed barbs + mini spring/worm clamps eliminate micro-leaks. |
| Bleed valve whistle | `A08` needle-valve vents into a side chamber — stuff a `5 mm` pinch of open-cell aquarium sponge/foam into the `Ø4 mm` side vent hole to muffle any high-frequency hiss. |
| Gear clatter | `A04` & `A05` use **20° double-helical (herringbone) involute teeth** with `0.25 mm` FDM backlash; lubricate lightly with silicone or PTFE grease. |
| Bellows slap / end-stop thump | `A01` pleats stay between `7.7 mm` and `14.0 mm` pitch (never bottom out flat); add `2 mm` craft-foam pads on `A02` top/bottom stops if needed. |
| Guide-rod squeak | Print `A03` in PETG, ream `Ø4.4 mm` guide bores cleanly, and grease M4 stainless rods with dry PTFE or silicone grease. |
| Motor whine | Mount JGA25-370 behind the MDF backing board on `2 mm` TPU/rubber isolation washers; drive with `>= 20 kHz` ultrasonic PWM (ESP32 LEDC). |

![Part A Components](renders/part_a_components.png)

---

## 3. Part B — Throat Voice Machinery, Silent Strain & Closed Artery Valve

![Part B Throat Voice Machinery Assembly](renders/ASM_throat_voice_views.png)

### 3.1 Elaborate Disconnected Voice Machine (`B01–B04` + Real Rubber O-Ring Belt)
Mounted beside the exiled throat at `(872, 260)` (canonical Y-down), total assembled envelope **`84.0 x 72.1 x 32.1 mm`**:
- **`B01` Chassis Base (OPTIONAL — OMIT PER W26/R2):** To avoid a "Warhammer terrain tray" look (`REVIEW_R2.md` P1-1), **omit the rounded-rectangle `B01` printed tray** and bolt the pulleys, mini-bellows pedestal, and `B03` reed box directly onto the weathered sheet-metal plate `CP-3` (`docs/LAYOUT.md`, `docs/REAL_MATERIALS.md`) or main board with blackened M3 socket-head screws.
- **`B02` Mini Voice Bellows (`30 x 20 x 34 mm`, TPU 95A):** 5 fine accordion pleats (`1.0 mm` wall, support-free), oriented vertically along `Y` on the right side of the assembly.
- **`B03` Steampunk Organ Reed Box (`51 x 42.5 x 25.6 mm`, PETG):** Ribbed windchest with bolted front inspection cover, **4 graduated organ-pipe resonator stubs** (with carved organ mouths), side wind-duct to the mini bellows, and a **`10 mm` barbed + flanged trachea airway port** pointing upper-left toward the torn trachea run.
- **`B04` Pulleys & Linkage Kit (PETG):** `Ø28 mm` 6-spoke drive pulley, `Ø20 mm` 5-spoke driven pulley with eccentric crank pin (`r = 5.5 mm`), mini-bellows cap plate, and `24 mm` connecting link showing how the driven pulley *would* pump the mini bellows into the reed box if connected.
- **Slipped Slack Belt — REAL BLACK RUBBER O-RING (`B05` RIGID PRINTED BELT DELETED per W26/R2):** **Do NOT print `B05` in TPU/PLA.** A rigid 3D-printed loop pretending to be a limp slipped belt reads as comedy at 50 cm (`REVIEW_R2.md` P1-1). Instead, drape a **real `3 mm × Ø55 mm ID` black Buna-N/nitrile rubber O-ring** or a **salvaged black rubber printer/cassette/DVD drive belt** (`docs/REAL_MATERIALS.md`, `RM-2`) loosely around the lower-left drive pulley, slipped off the driven pulley rim and hanging in a natural gravity catenary.

### 3.2 Silent Live Movement — Throat Strain ("The Scream You Don't Hear")
- **`B06` Plated-Shut Throat Collar (`54 x 70.4 x 42 mm`, PETG):** Two curved industrial armor plates straddling the `~30 mm` OD silicone throat tube. The upper plate bolts rigidly to the board; the lower jaw-like constriction plate hinges on an M3 pin on its left side and has a drive tab extending through a `12 x 16 mm` slot in the backing board.
- **`B07` Rear Servo & Silent Eccentric Cam (`76.5 x 47 x 14 mm`, PETG):** Mounts a standard 9g micro-servo (`SG90` / `MG90S`, `23 x 12.5 mm` body) inside the `30 mm` rear service cavity. The `3.5 mm`-throw eccentric cam bolts onto a stock servo horn and drives the `38 mm` guided pushrod to constrict the throat collar by **`3.5 mm`** when `TENSE`.
- **Silence protocol:** Ramp servo angle slowly in firmware (`15–25 deg/s`, `0.6–1.0 s` squeeze) and isolate the bracket with a `1 mm` foam pad behind the MDF board; the silicone throat absorbs all mechanical backlash.

### 3.3 Optional Scalloped Handwheel (`B08_alt_scalloped_handwheel_for_W11_petg.stl`)
- **Duplicate W9 valve body deleted (W23):** W9's pipe-saddle valve body (`B08_artery_valve_wheel_petg.stl` & `ASM_artery_valve_complete.stl`) was deleted in favor of W11's superior sealing silicone-diaphragm valve (`03_valve_*`, relocated to `(715, 290)` to clear REV4 Eye `(795, 330)`).
- **`B08_alt_scalloped_handwheel_for_W11_petg.stl` (`33.0 x 32.9 x 7.5 mm`, PETG):** Standalone `Ø33 mm` 6-spoke scalloped industrial handwheel (`4.1 mm` M4 stem bore) retained as an optional aesthetic drop-in wheel for W11's valve. Paint weathered oxide-red or dark gunmetal with grime wash.

![Part B Components](renders/part_b_components.png)

---

## 4. Print Settings (Bambu Lab A1 Mini — `180 x 180 x 180 mm`)

| Material | Parts | Nozzle / Layer | Walls / Infill | Supports | Key Notes |
|---|---|---|---|---|---|
| **TPU 95A** | `A01`, `B02` *(print in matte black; **`B05` deleted — use real rubber O-ring**)* | `0.4 mm` / `0.16 mm` | 3 walls (`1.2 mm` solid) / 100% | **None** | Dry filament first! Slow print (`25–35 mm/s`), `0.5 mm` retraction, `Seam = Aligned` on rear face of `A01` for airtight pleats. |
| **PETG** | `A02–A10`, `B01`, `B03`, `B04`, `B06–B08` | `0.4 mm` / `0.20 mm` | 4 walls / 25% gyroid | **None** (except light tree support under `A08` side barbs if drooping) | Print `A04`/`A05` gears at `0.16 mm` layer height for silent herringbone teeth. |

---

## 5. Hardware BOM (Fasteners & Tubing)

*Note: Costs below are rough Australian retail estimates (`UNVERIFIED` — confirm exact listings at Bunnings / Jaycar / Core Electronics / AliExpress before purchase).*

- **Guide rods (2x):** `M4 x 140 mm` stainless steel smooth rod or threaded rod (smooth preferred; Bunnings / eBay AU, ~A$3–6 `UNVERIFIED`)
- **Tubing:**
  - `12 mm ID` (or `10 mm ID` stretched warm) flexible silicone/PVC tube, `~60 mm` short coupler from `A02` base barb to `A08` manifold inlet
  - `6 mm ID x 9 mm OD` soft silicone tubing, `~1.0 m` total for Big Lung + Small Lung bronchi (covered in tissue-textured sleeve later)
  - `10 mm ID` tubing stub (`~250 mm`) for the decorative torn trachea run
- **Clamps:** 4x mini spring hose clips or zip-ties for barbed fittings
- **Fasteners:**
  - `16x M3 x 12 mm` bolts + nuts (bellows `A10` cuff clamp rings, 8 bottom + 8 top)
  - `6x M3 x 10 mm` screws (voice machine `B01`, reed box `B03`, valve wheel `B08`, throat hinge `B06`)
  - `4x M4 x 16 mm` bolts + nyloc nuts (crank pin, rocker ends, pushrod clevis)
  - `2x M5 x 25 mm` shoulder bolts / shafts (crank gear `A04` & walking-beam `A06` pivots into backing board)
  - `4x M4 x 20 mm` wood/MDF screws (mount `A02` frame & `A08` manifold to backing board)
  - `1x M3 x 6 mm` setscrew (`A05` pinion to motor D-shaft)
  - `2x M2 x 8 mm` screws (mount `B07` eccentric cam to 9g servo horn)
- **Lubricant:** Silicone grease or PTFE dry lube (Bunnings, ~A$8 `UNVERIFIED`)

---

## 6. Assembly Steps

### Part A — Lung Drive
1. **Seal & Clamp Bellows:** Place `A01` TPU bellows bottom cuff onto `A02` base frame (`Y = 0`), lay one `A10` clamp ring on top, and tighten `8x M3 x 12` bolts evenly in a star pattern (add a thin smear of neutral-cure silicone sealant if bench test shows any seam weep).
2. **Install Guides & Platen:** Slide the two greased `M4 x 140 mm` guide rods through `A02` top retainer blocks, through `A03` moving platen bushings, and into `A02` base sockets. Clamp `A01` top cuff to `A03` with the second `A10` clamp ring (`8x M3 x 12`). Confirm platen slides smoothly by hand with zero bind.
3. **Mount Gear & Linkage:** Bolt `A02` to the backing board at `(554, 280)`. Mount the 12V lung gearmotor behind the board at `(384.85, 280)` (canonical Y-down) with its D-shaft protruding through; secure `A05` 15T pinion with M3 setscrew. Mount `A04` 30T crank gear (`m=2.0`) on an M5 shaft at `(430, 280)` with the W23 R3-B9 slip-clutch hub (`slip_clutch_flange_6mmD.stl`), meshing smoothly with `A05` at `CD = 45.15 mm`. Mount `A06` walking-beam rocker on an M5 pivot at `(492, 210)`. Connect `A07` `70 mm` conrod (crank pin -> rocker left arm) and `66 mm` pushrod (rocker right arm -> `A03` clevis) with M4 bolts + nyloc nuts (tighten to snug-free pivot, not crushed).
4. **Plumb Airway Manifold:** Mount `A08` at `(554, 385)` (canonical Y-down). Couple `A02` bottom barb to `A08` top inlet with a short `~40 mm` length of `12 mm` ID tubing + clamps. Thread `A09` M6 leak needle into the left boss and M5 phase-lag screw into the front boss. Tuck a `5 mm` pinch of open-cell foam into the `Ø4 mm` muffler vent hole.

### Part B — Throat Voice Machine & Strain Collar
1. **Assemble Voice Machine:** Mount `B03` reed box and `B02` mini bellows (with `B04` top cap plate) directly onto weathered steel plate `CP-3` (or board; omit `B01` tray) at `(872, 260)`. Install drive (`Ø28`) and driven (`Ø20`) pulleys on blackened M4 socket screws; snap `24 mm` link between driven pulley eccentric pin and mini-bellows cap pin. Drape a **real black rubber O-ring (`Ø55 mm ID × 3 mm`) or salvaged rubber belt** (`RM-2`) over the drive pulley and hanging slack off the driven pulley.
2. **Assemble Silent Throat Strain:** Cut a `12 x 16 mm` slot in the MDF backing board at `(855, 140)` (canonical Y-down) for the `B07` pushrod. Bolt `B06` fixed upper armor plate over the silicone throat tube; hinge the pivoting jaw plate on an M3 pin with its drive tab aligned to the slot. On the rear of the board, mount `B07` servo bracket + 9g servo + eccentric cam + pushrod connected to the jaw tab. Test slow-ramp `0..90 deg` travel (`3.5 mm` constriction) before final tightening.
3. **Install Closed Artery Valve:** Use W11's sealing silicone-diaphragm valve (`03_valve_*`) at `(715, 290)` (canonical Y-down, clearing REV4 Eye `(795, 330)`) as a sealed decorative branch; optionally fit W9's `B08_alt_scalloped_handwheel_for_W11_petg.stl` on the valve stem locked **CLOSED**.

---

## 7. Pre-Installation Bench Test Procedure (Before Installing Silicone Lungs)

Perform all 5 checks on the workbench *before* casting or attaching the final silicone lungs:

1. **Bellows Airtightness Check (Soap-Bubble Test):**
   - Plug both `6 mm` lung outlets on `A08` with short folded-over tubes + clamps, and screw the M6 leak needle (`A09`) fully closed.
   - Compress `A03` moving platen halfway down by hand and hold for `10 s`. You should feel steady pneumatic spring-back.
   - Brush soapy water over the `A01` TPU pleat seams and `A10` cuff joints: **zero bubbles** should appear. (If pleats weep, bump TPU flow rate `+4%` and re-print `A01`.)
2. **Swept Volume Verification (Water Displacement or Syringe Test):**
   - Connect one `6 mm` outlet to an inverted water-filled `250 mL` measuring jug submerged in a bowl (plug the second outlet, close leak valve).
   - Cycle the crank through one full compression stroke (`44 mm`): confirm **`>= 105 mL`** of air displaced into the jug (target `~115–122 mL`).
3. **Dummy-Lung Inflation & Exhale Shaping Test:**
   - Slip two cheap nitrile gloves (fingers knotted) or `~100 mm` balloons onto the two `6 mm` lung outlets as dummy lungs.
   - Run the motor at `60%` PWM for `1.0 s` inhale, then `30%` PWM return. Open the `A09` M6 leak needle `1/4` turn at a time until the dummy lungs deflate smoothly over `2.5–3.5 s` without sucking concave.
   - Turn the `A09` M5 phase-lag screw inward until the Small Lung dummy clearly lags `~0.3 s` behind the Big Lung dummy.
4. **Low-RPM Anti-Stall Stress Test:**
   - With a simple water-column U-tube manometer (clear tube taped to a ruler with `35 cm` water = `3.4 kPa` worst-case back-pressure) on one branch, step motor PWM down to `35%` and verify the crank completes 10 consecutive revolutions without stalling, including dead-stop restarts with the `20 ms / 60%` kick-start pulse.
5. **Quietness Audit (Room-Level):**
   - Run the complete Part A assembly + Part B throat strain servo from `1.5 m` away in a quiet bedroom. Confirm: no gear clatter, no air hiss from `A08` muffler, no bellows end-stop slap, and silent throat constriction.

---

## 8. STL Validation Results (100% Pass)

All files independently validated after writing to disk using `trimesh 5.2.5` + `manifold3d 4.0.0`.

### Part A — `cad/pneumatics/stl/lung_drive/`
| File | Material | BBox `X x Y x Z` (mm) | Volume (`cm^3`) | Triangles | Watertight / Manifold | Fits A1 Mini (`<=180`) |
|---|---|---:|---:|---:|:---:|:---:|
| `A01_lung_bellows_tpu.stl` | TPU 95A | `152.0 x 30.0 x 108.0` | `47.36` | `8,416` | PASS | PASS |
| `A02_bellows_base_frame_petg.stl` | PETG | `174.0 x 163.0 x 28.0` | `108.56` | `2,408` | PASS | PASS |
| `A03_bellows_moving_platen_petg.stl` | PETG | `174.0 x 27.0 x 28.0` | `49.73` | `924` | PASS | PASS |
| `A04_crank_drive_gear_m2_30t_petg.stl` | PETG | `63.8 x 63.8 x 20.0` | `25.29` | `33,264` | PASS | PASS |
| `A05_motor_pinion_m2_15t_petg.stl` | PETG | `33.8 x 33.8 x 18.0` | `8.25` | `16,496` | PASS | PASS |
| `A06_walking_beam_rocker_petg.stl` | PETG | `138.0 x 22.0 x 14.0` | `22.68` | `840` | PASS | PASS |
| `A07_conrod_and_pushrod_petg.stl` | PETG | `82.0 x 31.5 x 6.0` | `9.12` | `776` | PASS | PASS |
| `A08_airway_y_manifold_petg.stl` | PETG | `67.0 x 62.7 x 26.0` | `32.28` | `4,676` | PASS | PASS |
| `A09_leak_valve_needle_knob_petg.stl` | PETG | `38.3 x 17.8 x 24.0` | `2.98` | `1,208` | PASS | PASS |
| `A10_bellows_clamp_ring_petg.stl` | PETG | `152.0 x 30.0 x 4.0` | `8.71` | `960` | PASS | PASS |

### Part B — `cad/pneumatics/stl/throat_voice/`
| File | Material | BBox `X x Y x Z` (mm) | Volume (`cm^3`) | Triangles | Watertight / Manifold | Fits A1 Mini (`<=180`) |
|---|---|---:|---:|---:|:---:|:---:|
| `B01_voice_chassis_base_petg.stl` | PETG | `78.0 x 58.0 x 15.0` | `28.74` | `2,098` | PASS | PASS |
| `B02_voice_mini_bellows_tpu.stl` | TPU 95A | `30.0 x 20.0 x 34.0` | `3.23` | `5,568` | PASS | PASS |
| `B03_voice_reed_box_petg.stl` | PETG | `51.0 x 42.5 x 25.6` | `18.79` | `2,904` | PASS | PASS |
| `B04_voice_pulleys_and_linkage_petg.stl` | PETG | `67.5 x 55.0 x 13.0` | `8.11` | `3,812` | PASS | PASS |
| `B05_voice_slipped_belt_tpu.stl` | TPU 95A | `47.5 x 32.7 x 5.6` | `0.81` | `1,512` | PASS | PASS |
| `B06_throat_strain_collar_petg.stl` | PETG | `54.0 x 70.4 x 42.0` | `26.29` | `1,144` | PASS | PASS |
| `B07_throat_servo_cam_mount_petg.stl` | PETG | `76.5 x 47.0 x 14.0` | `13.43` | `1,040` | PASS | PASS |
| `B08_alt_scalloped_handwheel_for_W11_petg.stl` | PETG | `33.0 x 32.9 x 7.5` | `2.43` | `1,132` | PASS | PASS |

### Reference Assemblies (Visual / Integration Only — Not Printed as One Piece)
| File | BBox `X x Y x Z` (mm) | Triangles | Watertight |
|---|---:|---:|:---:|
| `ASM_lung_drive_complete.stl` | `273.0 x 252.7 x 31.0` | `69,128` | PASS |
| `ASM_throat_voice_complete.stl` | `84.0 x 72.2 x 32.1` | `15,870` | PASS |

---

## 9. Honest Risks & First-Article Print Tests Needed

1. **TPU 95A airtightness & fatigue life (`A01`):** FDM TPU pleats can develop pinhole leaks at the Z-seam or crack after tens of thousands of cycles if filament is damp or layer adhesion is weak. *Mitigation:* dry TPU before printing, test-print a 2-pleat slice first, and keep a fallback plan of a printed PETG piston + silicone O-ring if long-term TPU fatigue appears.
2. **Thread tapping on `A08` leak/phase bosses:** `A08` provides pilot bores (`5.2 mm` for M6, `4.3 mm` for M5) intended to be tapped or heat-set with brass inserts (`M6` / `M5`) so `A09` screws seal cleanly without wobble; verify thread fit on a test print.
3. **Herringbone backlash (`0.25 mm`) on A1 Mini:** Every printer's PETG extrusion varies slightly. Test-print `A05` + a 10-tooth sector of `A04` first to confirm silent, bind-free mesh at `45.15 mm` center distance before committing to the full assembly.
4. **Coordinate handoff with W5 (Gear Field) — RESOLVED (W23):** `A04` sits at canonical `(430, 280)` (`m=2.0, Z=30`, W5 duplicate removed) and `A05` sits at `(384.85, 280)` (`m=2.0, Z=15`, `CD = 45.15 mm`). W5's `layout_engine.py` registers the full W9 bellows + crank keep-out zone and passes with `>= 2.13 mm` clearance.
5. **Silicone lung wall thickness:** Actual inflation pressure depends strongly on the builder's silicone shore hardness and cast thickness; keep lung membranes `1.5–2.0 mm` in Shore 00-30 / 10A so peak pressure stays well below `3.5 kPa`.
