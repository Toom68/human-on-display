# Fit-Test Calibration Kit — Print FIRST Before Committing Filament

Print this kit **before** printing any production plates (~45 g total filament, ~2–2.5 hours on a Bambu Lab A1 Mini). Every filament brand, colour, and printer has ±0.05–0.15 mm real-world dimensional drift. Testing tolerances on 45 g of plastic saves kilograms of wasted gears and brackets.

## Kit Contents (7 STL files)

| File | Material to Test | Dimensions (mm) | What It Validates |
|---|---|---|---|
| `fit_test_gear_carrier.stl` | PLA+ (or PETG) | ~136 × 84 × 15.5 | Exact BOSL2 `gear_dist()` shaft centres + 608ZZ (22.05/22.15/22.25) & MR105ZZ (10.05/10.15/10.25) bearing bores |
| `fit_test_gears_m150.stl` | PLA+ | ~60 × 34 × 8.0 | Module 1.50 herringbone pair (16T + 20T, 25° helix, 0.15 mm backlash, 0.4 mm chamfer) |
| `fit_test_gears_m175.stl` | PLA+ | ~70 × 39 × 8.0 | Module 1.75 herringbone pair (16T + 20T, 25° helix, 0.15 mm backlash, 0.4 mm chamfer) |
| `fit_test_gears_m200.stl` | PLA+ | ~72 × 41 × 8.0 | Module 2.00 herringbone pair (14T + 18T, 25° helix, 0.15 mm backlash, 0.4 mm chamfer) |
| `fit_test_servo_pockets.stl` | PLA+ or PETG | ~122 × 66 × 12.0 | 9g micro servo (SG90/MG90S/FS90MG) pockets at 22.8 / 23.1 / 23.4 mm + MG996R at 41.0 × 20.1 mm |
| `fit_test_pipe_clamps.stl` | **PETG** (preferred) | ~166 × 26 × 12.0 | Snap-in C-clamps for 6 mm OD silicone vessel (5.8/6.0/6.2), 12 mm OD acrylic main (12.0/12.2/12.4), 16 mm OD acrylic main (16.0/16.2) |
| `fit_test_inserts_holes.stl` | PETG or PLA+ | ~136 × 48 × 10.0 | Heat-set brass insert blind bores (M3: 3.8/4.0/4.2, M4: 5.4/5.6/5.8, M5: 6.2/6.4/6.6) + direct screw holes |

---

## Slicer Settings for the Fit-Test Kit (Bambu Studio — A1 Mini, 0.4 mm nozzle)

Use the **exact same settings** you will use for production parts so tolerances match:
- **Gears (`m150`, `m175`, `m200`) + `gear_carrier`:** 0.16 mm Optimal, 4 wall loops, 30% gyroid infill, outer wall speed 60–80 mm/s, Scarf Joint seam (or aligned to root), elephant-foot compensation 0.15 mm, NO supports.
- **Servo pockets, Pipe clamps, Insert block:** 0.20 mm Standard, 4 wall loops, 20% gyroid infill, NO supports. Print `fit_test_pipe_clamps.stl` flat on its back so layers wrap around the C-clamp curve (maximum snap-fit strength).

---

## Step-by-Step Verification & What To Adjust

### 1. Gear Mesh & Bearing Bore Test
1. **Herringbone pair fit:** Slide each pair (`m150`, `m175`, `m200`) **simultaneously** onto its matching labelled pair of posts on `fit_test_gear_carrier.stl` (herringbone teeth lock axially, so drop both gears together).
2. **Spin check:** Flick one gear lightly with a finger.
   - **PASS:** Spins freely for ≥1 full revolution with almost zero resistance and a faint soft purr (no *tick-tick* per revolution).
   - **TOO TIGHT / BINDS:** Check bottom layer for elephant's foot first. If clean, apply **XY Contour Compensation = −0.03 to −0.05 mm** in Bambu Studio (Quality → Precision) OR increase `backlash` from `0.15` to `0.20` mm in OpenSCAD.
   - **TOO LOOSE / RATTLES:** Decrease `backlash` to `0.10` mm (rare on FDM).
3. **Bearing bores (608ZZ & MR105ZZ):** Press a 608ZZ bearing into `22.05`, `22.15`, `22.25` (and MR105ZZ into `10.05`, `10.15`, `10.25`).
   - **Target:** Firm thumb-press fit — bearing stays seated without glue, does not crack the plastic boss, and inner race spins freely.
   - Record your winning bore size (usually `22.15` and `10.15` on a calibrated A1 Mini). If even `.25` is too tight, set **XY Hole Compensation = +0.05 mm** in Bambu Studio.

### 2. Servo Pocket Test
1. Test-fit one **9g micro servo** (SG90 / MG90S / Feetech FS90MG) into `22.8`, `23.1`, and `23.4` pockets, routing the servo cable through the side relief slot.
   - **Target:** Drops in smoothly with slight friction, mounting ears sit flush, M2 screws bite cleanly into the 1.8 mm pilot holes.
2. Test-fit the **MG996R** (ribcage actuator) into the `41.0 × 20.1` pocket and verify M3 mounting hole alignment.
3. If your servo brand is slightly oversized (cheap AliExpress clones vary by ±0.4 mm), note the winning pocket width and adjust **XY Hole Compensation** before printing the eye modules (`W7`) and ribcage mount (`W8`).

### 3. Pipe Clamp Test
1. Snap a short offcut of your actual tubing into each bore group:
   - **6 mm OD silicone vessel** → `5.8`, `6.0`, `6.2`
   - **12 mm OD rigid acrylic main** → `12.0`, `12.2`, `12.4`
   - **16 mm OD rigid acrylic main** → `16.0`, `16.2`
2. **Target for rigid acrylic:** Snaps in with moderate thumb force, holds the pipe firmly without rattling, and **does not crack the acrylic** or snap the clamp arms. (If PLA+ snaps, switch pipe clamps to **PETG** — recommended.)
3. **Target for soft silicone:** Slight pinch (`5.8` or `6.0`) holds the tube without kinking or restricting flow.

### 4. Heat-Set Insert & Fastener Hole Test
1. **Heat-set inserts (Row 1):** Set soldering iron to **200–210°C for PLA+** or **235–245°C for PETG**. Press an M3/M4/M5 brass insert straight down with gentle pressure until flush, let cool 30 s, then thread a bolt in and tug firmly.
   - **Target:** Insert melts in cleanly with no molten plastic plugging the internal threads, and cannot be pulled out by hand.
   - If plastic oozes into threads, step up +0.2 mm. If the insert spins or pulls out, step down −0.2 mm.
2. **Direct screw holes (Row 2):** Check which diameter gives a clean **self-tapping bite** (usually M3→2.8, M4→3.8, M5→4.8) vs a **free clearance pass** (M3→3.2/3.4, M4→4.2/4.4, M5→5.2/5.4).

---

## Calibration Sign-Off Checklist
Before printing Plate 1, record your A1 Mini's verified offsets here:
- [ ] Gear mesh: `m1.50` / `m1.75` / `m2.00` spin freely (XY Contour Comp: `____ mm`)
- [ ] Winning 608ZZ bore: `22.__ mm` | Winning MR105ZZ bore: `10.__ mm` (XY Hole Comp: `____ mm`)
- [ ] Winning 9g servo pocket: `____ mm` | MG996R fits: Yes / No
- [ ] Winning pipe clamps: 6 mm → `____` | 12 mm → `____` | 16 mm → `____`
- [ ] Winning heat-set inserts: M3 → `____` | M4 → `____` | M5 → `____`
