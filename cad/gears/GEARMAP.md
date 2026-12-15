# GEARMAP — HUMAN ON DISPLAY (Worker W5: Gear System CAD Package)

Complete engineering reference for the 3-plane, 65-gear kinetic field on the **914 x 610 mm** landscape backing board (origin `(0, 0)` at bottom-left).

![Top-View Gear Field Layout](layout/gear_layout_topview.png)

---

## 1. System Architecture & Summary Metrics

| Metric | Value |
|---|---|
| Board Dimensions | 914 x 610 mm (15 mm perimeter frame margin) |
| Depth Planes | 3 planes — **Plane 0 (Deep)**: Z = 4–11 mm, **Plane 1 (Mid)**: Z = 14–21 mm, **Plane 2 (Front)**: Z = 24–29 mm |
| Total Placed Gears / Wheels | **65** (56 active driven, 1 heart-pulse escape wheel, 8 static / flesh-jammed) |
| Verified Meshing Pairs | **43** same-plane involute meshes + **7** coaxial cross-plane transfers |
| Max Center-Distance Error | **0.00005 mm** (target `< 0.01 mm`) |
| Min Non-Meshing Clearance | **2.15 mm** (target `>= 1.50 mm`) |
| Unique Validated STLs | **46** files (**172** total print instances incl. 46 chain links & 54 standoffs) |
| Manifold & A1 Mini Validation | **46 / 46 PASS** (`is_watertight=True`, `is_volume=True`, all `<= 180x180x180 mm`) |
| Estimated Filament (PLA/PETG) | **~408 g** (598.4 cm3 solid volume @ 25% gyroid infill, 4 perimeters) across **8 A1 Mini plates** |

---

## 2. Module Choices & Tooth Profile Geometry

All involute gears follow **ISO 53 / DIN 867** with a **20 deg pressure angle** and transverse module `m`:

- **`m = 2.5 mm`** (5 gears — Train M1 primary drive): Heavy, visually commanding teeth around the `(300, 430)` anchor (`M1_01_big_drive`, Z=32, OD 85 mm). Resists wear on the highest-torque motor pinion (`JGA25` Z=12).
- **`m = 2.0 mm`** (59 gears — main field, bellows crank, trapped eye, REV4 occluder rear ring, worm set): Optimal strength-to-detail balance for a 0.4 mm FDM nozzle (~4.0 mm tooth height, crisp involute flank with 0.16 mm layers).
- **`m = 1.5 mm` / HTD-3M** (1 pulley): Disengaged throat voice pulley (`MECH_voice_pulley`, 18T) for a slack 6 mm timing belt.
- **Herringbone (`+/-20 deg` helix angle)** is used for all continuously running gear trains because:
  1. Continuous tooth contact eliminates spur-gear tooth-impact clatter (**hard quietness requirement**).
  2. Opposing chevron halves cancel axial thrust completely (no thrust washers needed; gears self-center axially on smooth M4 shafts).
  3. Every active gear train is verified **bipartite** (no odd cycles), so meshing gears strictly alternate helix hand (`+20 deg` / `-20 deg`) and never lock up.
- **Spur (`0 deg`)** is used only where required: the REV4 occluder rear drive interface (`M3_01` / `M3_02`) and static/jammed texture gears.

---

## 3. Motor Assignments, Anchor Points & Speed Estimates

Four low-cost, quiet DC gearmotors behind the backing board drive all 56 active gears (plus one hobby micro-servo ticking the heart escapement for staged causation):

| Motor / Actuator | Suggested Spec (Rear Cavity) | Shaft & Pinion | Anchor / Key Driven Nodes | Gear Ratio (to Motor) | Calm Speed (~5V PWM) | Normal (~8V PWM) | Tense (~12V) |
|---|---|---|---|---|---|---|---|
| **Motor M1** | 25 mm JGA25-370, 12 V 30 RPM | 4 mm D-shaft (`pinion_JGA25_m2.5_z12_n_t8.stl`) | `M1_01_big_drive` `(300, 430)` m=2.5 Z=32 + `(190, 360)` dense cluster (16 gears) | `-0.375x` (big drive) | ~4.7 RPM | ~7.5 RPM | ~11.3 RPM |
| **Motor M2** | 25 mm JGA25-370, 12 V 20 RPM | 4 mm D-shaft (`pinion_JGA25_m2.0_z14_n_t7.stl`) | `M2_01_bellows_crank` `(430, 330)` Z=30; `M2_02_trapped_eye` `(505, 360)` Z=32; `(560, 280)` cluster; `M2_10_cam_drive` (20 gears) | `-0.467x` (bellows), `-0.438x` (trapped eye), `+0.583x` (cam) | ~3.9 RPM (~15 s/breath) | ~6.2 RPM (~9.6 s/breath) | ~9.3 RPM (~6.4 s/breath) |
| **Motor M3** | N20 Micro Metal, 12 V 30 RPM | 3 mm D-shaft (`pinion_N20_m2.0_z12_n_t7.stl`) | `(660, 410)` dense cluster -> `M3_01_rev4_occluder` `(795, 330)` 5 wide teeth (14 gears) | `+0.318x` (REV4 occluder) | ~4.0 RPM (~0.33 blinks/s) | ~6.4 RPM (~0.53 blinks/s) | ~9.5 RPM (~0.80 blinks/s) |
| **Motor M4** | N20 Micro Metal, 12 V 60 RPM | 3 mm D-shaft -> `mech_worm_screw_m2.stl` | `M4_01_worm_wheel` `(75, 310)` Z=20 + slow left-edge cluster (6 gears) | `0.050x` (20:1 worm) | ~1.25 RPM | ~2.0 RPM | ~3.0 RPM |
| **Heart Pulse** | SG90 / MG90S micro-servo (rear) | Wire linkage to `mech_escapement_anchor.stl` | `HEART_01_escapement` `(280, 310)` 15T escape wheel | 1 tooth / beat | ~55 BPM | ~75 BPM | ~125 BPM |

> **Honest engineering note on staged causation:** Motor M1, Motor M2, and the Heart Escapement are driven by separate actuators synchronized by the microcontroller state machine. Visually, the heartbeat appears to tick the escapement and drive the machine into the lungs, while mechanically each train is decoupled so the escapement ticks never fight or stall the continuous gearmotors.

---

## 4. Auxiliary Mechanisms Placed in Layout

1. **Heart-Pulse Ratchet & Escapement** — `(280, 310)`, Plane 2: `mech_escape_wheel_15t.stl` + `mech_escapement_anchor.stl` pivoted at `(280, 341)` (31.0 mm center distance).
2. **Cam-Tapper (Flesh Tapper)** — `(596.7, 182.1)`, Plane 2 coaxial on `M2_10_cam_drive`: `mech_cam_lobe_2l.stl` (2-lobe snail drop cam, 6.5 mm lift) + `mech_cam_follower_arm.stl` pivoted beside it to tap the lower-right flesh patch.
3. **Worm + Helical Worm Wheel Set (20:1)** — `(75, 310)`, Plane 1: `mech_worm_screw_m2.stl` (single-start, `r_p = 7.0 mm`, axial pitch `6.283 mm`) held in `mech_worm_bracket.stl` at center distance `27.15 mm` from `mech_worm_wheel_m2.0_z20.stl` (helix angle = lead angle `8.13 deg`).
4. **Printable Roller Chain & Sprockets** — `(665, 58)` to `(801, 68)`, Plane 2: two `mech_sprocket_12t_p8.stl` sprockets (CD = 136.4 mm) + 46 snap-together `mech_chain_link_8mm.stl` links (pitch 8.0 mm).
5. **Disengaged Throat Voice Pulley** — `(855, 435)`, Plane 2: `mech_voice_pulley_18t_htd3m.stl` with a slack rubber/TPU belt draped off-pulley to tell the "silenced throat" backstory.
6. **Flesh-Jammed Static Gears** — `STATIC_01_jammed_flesh` `(255, 215)` and `STATIC_02_jammed_right` `(720, 215)`: exported with 3 intentionally stripped/broken teeth (`gear_jammed_broken_m2.0_z26.stl` and `z22`) for cost-free static texture.

---

## 5. Backlash Strategy & FDM Print Settings (Bambu Lab A1 Mini)

### Dual-Mechanism FDM Backlash
Standard 0.4 mm FDM walls expand horizontally by ~0.08–0.12 mm per face. To guarantee zero binding right off the A1 Mini build plate without sloppy rattle:
1. **Circular Tooth Thinning**: `0.10 mm` removed per gear at the pitch circle (`0.20 mm` combined per mesh).
2. **Center Distance Allowance**: `+0.15 mm` added to nominal pitch center distance:
   `a = (z1 + z2) * m / 2 + 0.15 mm`
   At `20 deg` pressure angle, this adds `2 * 0.15 * tan(20 deg) = 0.109 mm` tangential play plus `0.15 mm` radial tip-to-root clearance, for **`~0.31 mm` total mesh backlash**.
3. **Bore Clearances**:
   - Passive idler gears on smooth 4 mm / 5 mm stainless rods or M4 shoulder bolts: **`+0.20 mm`** (`4.20 mm` / `5.20 mm` bore).
   - Motor shaft pinions (N20 3 mm D-shaft, JGA25 4 mm D-shaft): **`+0.10 mm`** (`3.10 mm` / `4.10 mm` D-bore) + radial M2.5/M3 set-screw with captive M3 hex nut trap, OR optional split-clamp pinch-bolt pinions (`pinion_*_clamp_*.stl`).

### Recommended A1 Mini Print Settings
- **Material**: Matte PLA or PETG (PETG slightly quieter and tougher on motor pinions; PLA crisper for herringbone teeth).
- **Nozzle / Layer Height**: 0.4 mm nozzle, **0.16 mm layer height** (0.12 mm recommended for `mech_worm_screw_m2.stl` and motor pinions).
- **Walls / Infill**: 4 wall loops, 25% gyroid infill, **Outer Wall First** (or `Precise Wall` enabled in Bambu Studio) for accurate tooth pitch and bore diameter.
- **Elephant Foot Compensation**: `0.15 mm` (critical so Plane 0/1/2 herringbone bottom layers don't flare and rub).
- **Supports**: **NONE required** across all 46 STLs (including `anchor_rev4_occluder_5t_z24.stl`, which prints wide-tooth face down on the bed). Use a 5 mm outer brim only on `mech_worm_screw_m2.stl`.

---

## 6. Lubrication & Blood-Finishing Rules (Quiet Operation)

1. **Lubricant**: Apply a thin film of **PTFE dry spray lube** or **synthetic PTFE/silicone grease** (e.g., Super Lube synthetic grease, available at Jaycar/Bunnings) to meshing herringbone flanks, worm thread, and M4 shaft bores. **Never** use petroleum oil/WD-40 on PLA/PETG or near silicone organs.
2. **Keep Contact Surfaces Paint-Free**: Mask gear tooth flanks and shaft bores before weathering/bloodying. Apply dried blood splatters to gear webs, spokes, and backing board — real moving machines fling blood off teeth and keep contact bands clean.
3. **Vibration Isolation**: Mount all 4 rear motors through 2 mm EVA foam or TPU grommets onto the MDF backing board so motor gearbox hum does not resonate through the 914 x 610 mm panel.

---

## 7. Programmatic Mesh Verification Table (All 43 Meshes)

Every meshing pair was verified programmatically in `layout_engine.py`:

| Gear A | Gear B | Plane | Module | Teeth (A/B) | Target CD (mm) | Actual CD (mm) | Error (mm) | Helix Pair |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `M1_01_big_drive` | `M1_00_motor_pinion` | P1 | 2.5 | 32 / 12 | 55.150 | 55.150 | 0.00004 | `+1/-1` |
| `M1_01_big_drive` | `M1_02_heavy_upper` | P1 | 2.5 | 32 / 20 | 65.150 | 65.150 | 0.00000 | `+1/-1` |
| `M1_02_heavy_upper` | `M1_03_heavy_top` | P1 | 2.5 | 20 / 16 | 45.150 | 45.150 | 0.00004 | `-1/+1` |
| `M1_02_heavy_upper` | `M1_04_heavy_left` | P1 | 2.5 | 20 / 24 | 55.150 | 55.150 | 0.00002 | `-1/+1` |
| `M1_05_p0_hub` | `M1_06_c190_core` | P0 | 2.0 | 18 / 24 | 42.150 | 42.150 | 0.00002 | `+1/-1` |
| `M1_06_c190_core` | `M1_07_c190_w` | P0 | 2.0 | 24 / 18 | 42.150 | 42.150 | 0.00002 | `-1/+1` |
| `M1_07_c190_w` | `M1_08_c190_sw` | P0 | 2.0 | 18 / 22 | 40.150 | 40.150 | 0.00004 | `+1/-1` |
| `M1_06_c190_core` | `M1_09_c190_s` | P0 | 2.0 | 24 / 20 | 44.150 | 44.150 | 0.00000 | `-1/+1` |
| `M1_09_c190_s` | `M1_10_c190_se` | P0 | 2.0 | 20 / 16 | 36.150 | 36.150 | 0.00002 | `+1/-1` |
| `M1_05_p0_hub` | `M1_11_c190_nw` | P0 | 2.0 | 18 / 22 | 40.150 | 40.150 | 0.00005 | `+1/-1` |
| `M1_11_c190_nw` | `M1_12_ul_corner` | P0 | 2.0 | 22 / 16 | 38.150 | 38.150 | 0.00003 | `-1/+1` |
| `M1_11_c190_nw` | `M1_13_top_left` | P0 | 2.0 | 22 / 20 | 42.150 | 42.150 | 0.00001 | `-1/+1` |
| `M1_14_p2_accent1` | `M1_15_p2_accent2` | P2 | 2.0 | 14 / 18 | 32.150 | 32.150 | 0.00003 | `-1/+1` |
| `M2_01_bellows_crank` | `M2_00_motor_pinion` | P1 | 2.0 | 30 / 14 | 44.150 | 44.150 | 0.00005 | `+1/-1` |
| `M2_01_bellows_crank` | `M2_03_bridge_idler` | P1 | 2.0 | 30 / 16 | 46.150 | 46.150 | 0.00000 | `+1/-1` |
| `M2_03_bridge_idler` | `M2_02_trapped_eye` | P1 | 2.0 | 16 / 32 | 48.150 | 48.150 | 0.00001 | `-1/+1` |
| `M2_02_trapped_eye` | `M2_04_c560_top` | P1 | 2.0 | 32 / 20 | 52.150 | 52.150 | 0.00001 | `+1/-1` |
| `M2_04_c560_top` | `M2_05_c560_core` | P1 | 2.0 | 20 / 26 | 46.150 | 46.150 | 0.00000 | `-1/+1` |
| `M2_05_c560_core` | `M2_06_c560_w` | P1 | 2.0 | 26 / 18 | 44.150 | 44.150 | 0.00004 | `+1/-1` |
| `M2_05_c560_core` | `M2_07_c560_e` | P1 | 2.0 | 26 / 22 | 48.150 | 48.150 | 0.00001 | `+1/-1` |
| `M2_05_c560_core` | `M2_08_c560_s` | P1 | 2.0 | 26 / 20 | 46.150 | 46.150 | 0.00000 | `+1/-1` |
| `M2_07_c560_e` | `M2_09_c560_se` | P1 | 2.0 | 22 / 18 | 40.150 | 40.150 | 0.00002 | `-1/+1` |
| `M2_09_c560_se` | `M2_10_cam_drive` | P1 | 2.0 | 18 / 24 | 42.150 | 42.150 | 0.00002 | `+1/-1` |
| `M2_11_p0_deep1` | `M2_12_p0_deep2` | P0 | 2.0 | 18 / 28 | 46.150 | 46.150 | 0.00001 | `+1/-1` |
| `M2_12_p0_deep2` | `M2_13_p0_deep3` | P0 | 2.0 | 28 / 22 | 50.150 | 50.150 | 0.00003 | `-1/+1` |
| `M2_11_p0_deep1` | `M2_14_p0_deep4` | P0 | 2.0 | 18 / 24 | 42.150 | 42.150 | 0.00001 | `+1/-1` |
| `M2_01_bellows_crank` | `M2_16_mid_low` | P1 | 2.0 | 30 / 22 | 52.150 | 52.150 | 0.00002 | `+1/-1` |
| `M2_16_mid_low` | `M2_17_low_center` | P1 | 2.0 | 22 / 18 | 40.150 | 40.150 | 0.00004 | `-1/+1` |
| `M3_01_rev4_occluder` | `M3_02_occ_driver` | P1 | 2.0 | 24 / 14 | 38.150 | 38.150 | 0.00000 | `+0/+0` |
| `M3_03_p0_bridge` | `M3_04_c660_e` | P0 | 2.0 | 22 / 24 | 46.150 | 46.150 | 0.00002 | `+1/-1` |
| `M3_04_c660_e` | `M3_05_c660_core` | P0 | 2.0 | 24 / 26 | 50.150 | 50.150 | 0.00004 | `-1/+1` |
| `M3_05_c660_core` | `M3_00_motor_pinion` | P0 | 2.0 | 26 / 12 | 38.150 | 38.150 | 0.00003 | `+1/-1` |
| `M3_05_c660_core` | `M3_06_c660_nw` | P0 | 2.0 | 26 / 20 | 46.150 | 46.150 | 0.00002 | `+1/-1` |
| `M3_06_c660_nw` | `M3_07_c660_top` | P0 | 2.0 | 20 / 22 | 42.150 | 42.150 | 0.00000 | `-1/+1` |
| `M3_04_c660_e` | `M3_08_c660_ne` | P0 | 2.0 | 24 / 20 | 44.150 | 44.150 | 0.00002 | `-1/+1` |
| `M3_08_c660_ne` | `M3_09_ur_high` | P0 | 2.0 | 20 / 18 | 38.150 | 38.150 | 0.00003 | `+1/-1` |
| `M3_05_c660_core` | `M3_10_c660_sw` | P0 | 2.0 | 26 / 18 | 44.150 | 44.150 | 0.00005 | `+1/-1` |
| `M3_11_p1_top1` | `M3_12_p1_top2` | P1 | 2.0 | 18 / 22 | 40.150 | 40.150 | 0.00003 | `-1/+1` |
| `M3_12_p1_top2` | `M3_13_p1_top3` | P1 | 2.0 | 22 / 16 | 38.150 | 38.150 | 0.00000 | `+1/-1` |
| `M4_02_p0_slow1` | `M4_03_p0_slow2` | P0 | 2.0 | 16 / 22 | 38.150 | 38.150 | 0.00004 | `+1/-1` |
| `M4_03_p0_slow2` | `M4_04_p0_slow3` | P0 | 2.0 | 22 / 18 | 40.150 | 40.150 | 0.00002 | `-1/+1` |
| `M4_02_p0_slow1` | `M4_05_p0_slow4` | P0 | 2.0 | 16 / 20 | 36.150 | 36.150 | 0.00002 | `+1/-1` |
| `M4_05_p0_slow4` | `M4_06_p0_slow5` | P0 | 2.0 | 20 / 16 | 36.150 | 36.150 | 0.00002 | `-1/+1` |

---

## 8. Bambu Lab A1 Mini Print Plate Schedule (8 Plates)

![A1 Mini Print Plates](layout/print_plates_a1_mini.png)

| Plate | Parts | Max Z | Contents Summary |
|---|---:|---:|---|
| Plate 1 | 15 | 16.5 mm | anchor_bellows_crank_m2.0_z30_p, anchor_trapped_eye_m2.0_z32_p, gear_hb_m2.5_z24_p_t8_b4.2, gear_hb_m2.5_z32_p_t8_b5.2, mech_cam_lobe_2l, ... |
| Plate 2 | 13 | 34.0 mm | anchor_rev4_occluder_5t_z24, gear_hb_m2.0_z26_p_t7_b4.2, gear_hb_m2.0_z28_n_t7_b4.2, gear_spur_m2.0_z28_0_t7_b4.2, mech_cam_follower_arm, ... |
| Plate 3 | 10 | 8.0 mm | gear_hb_m2.0_z22_n_t7_b4.2, gear_hb_m2.0_z26_p_t7_b4.2, gear_hb_m2.5_z20_n_t8_b4.2, gear_jammed_broken_m2.0_z26, gear_spur_m2.0_z26_0_t7_b4.2, ... |
| Plate 4 | 10 | 7.0 mm | gear_hb_m2.0_z22_p_t7_b4.2, gear_hb_m2.0_z24_n_t7_b4.2, gear_spur_m2.0_z24_0_t7_b4.2, spacer_p0_h4mm_m4 |
| Plate 5 | 19 | 18.5 mm | gear_hb_m2.0_z16_n_t7_b4.2, gear_hb_m2.0_z16_p_t7_b4.2, gear_hb_m2.0_z20_n_t7_b4.2, gear_hb_m2.0_z22_p_t7_b4.2, gear_hb_m2.5_z16_p_t8_b4.2, ... |
| Plate 6 | 32 | 8.0 mm | gear_hb_m2.0_z14_n_t5_b4.2, gear_hb_m2.0_z18_n_t7_b4.2, gear_hb_m2.0_z20_n_t7_b4.2, gear_hb_m2.0_z20_p_t7_b4.2, mech_chain_link_8mm, ... |
| Plate 7 | 17 | 16.0 mm | gear_hb_m2.0_z14_p_t5_b4.2, gear_hb_m2.0_z16_p_t7_b4.2, gear_hb_m2.0_z18_n_t7_b4.2, gear_hb_m2.0_z18_p_t5_b4.2, gear_hb_m2.0_z18_p_t7_b4.2, ... |
| Plate 8 | 56 | 24.0 mm | mech_chain_link_8mm, pinion_JGA25_clamp_m2.0_z14_n, pinion_JGA25_m2.0_z14_n_t7, pinion_N20_clamp_m2.0_z12_n, pinion_N20_m2.0_z12_n_t7, ... |

---

## 9. 3D Shaded Previews

### Key Gears & Motor Pinions
![Key Gears & Pinions](renders/preview_gears_and_pinions.png)

### Printable Small Mechanisms
![Printable Small Mechanisms](renders/preview_mechanisms.png)

---

## 10. Complete Deduplicated STL Inventory & Manifold Validation (46 Unique Files)

Every STL was reloaded from disk with `trimesh` and verified watertight, consistently wound, positive-volume, and within `180 x 180 x 180 mm`:

| STL Filename | Qty | Extents (mm) | Volume (mm3) | Watertight | Status |
|---|---:|---|---:|---|---|
| `anchor_bellows_crank_m2.0_z30_p.stl` | 1 | 64.0 x 64.0 x 16.5 | 10679 | True | PASS |
| `anchor_rev4_occluder_5t_z24.stl` | 1 | 79.1 x 83.2 x 8.0 | 14743 | True | PASS |
| `anchor_trapped_eye_m2.0_z32_p.stl` | 1 | 68.0 x 68.0 x 7.0 | 12571 | True | PASS |
| `gear_hb_m2.0_z14_n_t5_b4.2.stl` | 1 | 32.0 x 31.8 x 5.0 | 2914 | True | PASS |
| `gear_hb_m2.0_z14_p_t5_b4.2.stl` | 1 | 32.0 x 31.8 x 5.0 | 2915 | True | PASS |
| `gear_hb_m2.0_z16_n_t7_b4.2.stl` | 3 | 36.0 x 36.0 x 7.0 | 5390 | True | PASS |
| `gear_hb_m2.0_z16_p_t7_b4.2.stl` | 3 | 36.0 x 36.0 x 7.0 | 5392 | True | PASS |
| `gear_hb_m2.0_z18_n_t7_b4.2.stl` | 4 | 40.0 x 39.9 x 7.0 | 6879 | True | PASS |
| `gear_hb_m2.0_z18_p_t5_b4.2.stl` | 1 | 40.0 x 39.8 x 5.0 | 4915 | True | PASS |
| `gear_hb_m2.0_z18_p_t7_b4.2.stl` | 6 | 40.0 x 39.9 x 7.0 | 6881 | True | PASS |
| `gear_hb_m2.0_z20_n_t7_b4.2.stl` | 4 | 44.0 x 44.0 x 7.0 | 7728 | True | PASS |
| `gear_hb_m2.0_z20_p_t7_b4.2.stl` | 3 | 44.0 x 44.0 x 7.0 | 7730 | True | PASS |
| `gear_hb_m2.0_z22_n_t7_b4.2.stl` | 5 | 48.0 x 47.9 x 7.0 | 9052 | True | PASS |
| `gear_hb_m2.0_z22_p_t7_b4.2.stl` | 4 | 48.0 x 47.9 x 7.0 | 9054 | True | PASS |
| `gear_hb_m2.0_z24_n_t7_b4.2.stl` | 4 | 52.0 x 52.0 x 7.0 | 10425 | True | PASS |
| `gear_hb_m2.0_z26_p_t7_b4.2.stl` | 2 | 56.0 x 55.9 x 7.0 | 11847 | True | PASS |
| `gear_hb_m2.0_z28_n_t7_b4.2.stl` | 1 | 60.0 x 60.0 x 7.0 | 9061 | True | PASS |
| `gear_hb_m2.5_z16_p_t8_b4.2.stl` | 1 | 45.0 x 45.0 x 8.0 | 9708 | True | PASS |
| `gear_hb_m2.5_z20_n_t8_b4.2.stl` | 1 | 55.0 x 55.0 x 8.0 | 13054 | True | PASS |
| `gear_hb_m2.5_z24_p_t8_b4.2.stl` | 1 | 65.0 x 65.0 x 8.0 | 12257 | True | PASS |
| `gear_hb_m2.5_z32_p_t8_b5.2.stl` | 1 | 85.0 x 85.0 x 8.0 | 18586 | True | PASS |
| `gear_jammed_broken_m2.0_z22.stl` | 1 | 48.0 x 47.7 x 7.0 | 8789 | True | PASS |
| `gear_jammed_broken_m2.0_z26.stl` | 1 | 56.0 x 55.7 x 7.0 | 11578 | True | PASS |
| `gear_spur_m2.0_z14_0_t8_b4.2.stl` | 1 | 32.0 x 31.4 x 8.0 | 4663 | True | PASS |
| `gear_spur_m2.0_z22_0_t7_b4.2.stl` | 1 | 48.0 x 47.7 x 7.0 | 9053 | True | PASS |
| `gear_spur_m2.0_z24_0_t7_b4.2.stl` | 2 | 52.0 x 52.0 x 7.0 | 10426 | True | PASS |
| `gear_spur_m2.0_z26_0_t7_b4.2.stl` | 1 | 56.0 x 55.7 x 7.0 | 11847 | True | PASS |
| `gear_spur_m2.0_z28_0_t7_b4.2.stl` | 1 | 60.0 x 60.0 x 7.0 | 9062 | True | PASS |
| `mech_escape_wheel_15t.stl` | 1 | 43.8 x 43.8 x 8.0 | 5970 | True | PASS |
| `mech_sprocket_12t_p8.stl` | 2 | 33.6 x 33.6 x 6.5 | 3689 | True | PASS |
| `mech_voice_pulley_18t_htd3m.stl` | 1 | 22.2 x 22.2 x 9.7 | 2481 | True | PASS |
| `mech_worm_wheel_m2.0_z20.stl` | 1 | 44.0 x 44.0 x 8.0 | 8834 | True | PASS |
| `pinion_JGA25_m2.0_z14_n_t7.stl` | 1 | 32.0 x 31.9 x 15.0 | 5079 | True | PASS |
| `pinion_JGA25_m2.5_z12_n_t8.stl` | 1 | 35.0 x 35.0 x 16.0 | 6339 | True | PASS |
| `pinion_N20_m2.0_z12_n_t7.stl` | 1 | 28.0 x 28.0 x 13.5 | 3496 | True | PASS |
| `mech_escapement_anchor.stl` | 1 | 38.8 x 47.2 x 8.0 | 2863 | True | PASS |
| `mech_cam_lobe_2l.stl` | 1 | 28.7 x 30.8 x 9.0 | 3798 | True | PASS |
| `mech_cam_follower_arm.stl` | 1 | 55.2 x 14.5 x 8.0 | 2720 | True | PASS |
| `mech_worm_screw_m2.stl` | 1 | 17.6 x 17.6 x 34.0 | 3841 | True | PASS |
| `mech_worm_bracket.stl` | 1 | 45.2 x 26.0 x 18.5 | 5438 | True | PASS |
| `mech_chain_link_8mm.stl` | 46 | 12.7 x 8.6 x 5.2 | 228 | True | PASS |
| `pinion_N20_clamp_m2.0_z12_n.stl` | 1 | 28.0 x 28.0 x 13.5 | 3740 | True | PASS |
| `pinion_JGA25_clamp_m2.0_z14_n.stl` | 1 | 32.0 x 31.9 x 15.0 | 5486 | True | PASS |
| `spacer_p0_h4mm_m4.stl` | 22 | 12.0 x 12.0 x 4.0 | 260 | True | PASS |
| `spacer_p1_h14mm_m4.stl` | 24 | 12.0 x 12.0 x 14.0 | 687 | True | PASS |
| `spacer_p2_h24mm_m4.stl` | 8 | 12.0 x 12.0 x 24.0 | 1114 | True | PASS |

---

## 11. Honest Physical-Print Testing Checklist (Untested Hardware)

All geometry, meshing center distances, clearances, bipartiteness, and STL manifold integrity are **mathematically verified**, but **zero parts have been physically printed or run on a motor yet**. Before printing all 8 plates, the builder MUST run a 20-minute **Calibration Mini-Test**:
1. **Backlash test pair**: Print 1x `gear_hb_m2.0_z18_p_t7_b4.2.stl` + 1x `gear_hb_m2.0_z18_n_t7_b4.2.stl` on the A1 Mini and test-mesh at `36.15 mm` center distance on two M4 bolts. If tight, increase `XY Contour Compensation` by `-0.04 mm` in Bambu Studio (or increase `tooth_thinning` in `gears_gen.py`).
2. **Motor D-shaft fit test**: Print 1x `pinion_JGA25_m2.5_z12_n_t8.stl` and 1x `pinion_N20_clamp_m2.0_z12_n.stl` and test-fit onto the actual delivered N20 / JGA25 shafts (D-shaft flats vary by +/-0.08 mm between batches).
3. **Chain link snap test**: Print 4x `mech_chain_link_8mm.stl` in PETG (PLA may crack on the C-socket snap ear; PETG flexes cleanly) and verify smooth wrap around `mech_sprocket_12t_p8.stl`.
4. **Worm thread smoothness**: Print `mech_worm_screw_m2.stl` at 0.12 mm layer height with brim and run-in with silicone grease against `mech_worm_wheel_m2.0_z20.stl` for 2 minutes before final assembly.
5. **Backing board drilling**: Print `layout/gear_layout_topview.svg` at 1:1 scale (tiled across A4 sheets) as a paper drill template for the 4 mm / 5 mm shaft holes so center distances stay within +/-0.2 mm.
