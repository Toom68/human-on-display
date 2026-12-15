# GEARMAP — HUMAN ON DISPLAY (W5 + W23 + W29 Compression Pass)

Complete engineering reference for the 3-plane, **132-gear** kinetic field on the **914 x 610 mm** landscape backing board in **canonical top-left origin (`Y-down`, Z forward from Main Board front face `Z=0`)** per `docs/INTEGRATION.md` and the W29 Compression Thesis (`docs/DECISIONS.md`).

![Top-View Gear Field Layout](layout/gear_layout_topview.png)

---

## 1. System Architecture & Summary Metrics

| Metric | Value |
|---|---|
| Coordinate Frame | **Canonical Y-down** — `(0,0)` top-left, `+X` right, `+Y` down, `+Z` forward from Main Board face |
| Board Dimensions | 914 x 610 mm (15 mm perimeter frame margin) |
| Reconciled Depth Planes (W5+W6) | **Plane 0 (Deep)**: Z = 1.5–8.5 mm, **Plane 1 (Mid)**: Z = 14.5–21.5 mm, **Plane 2 (Front)**: Z = 26.5–31.5 mm (clears W6 Plate 1 at Z=10.0–13.5 mm and Plate 2 at Z=22.5–25.5 mm) |
| Total Placed Gears / Wheels | **132** (123 active driven across M1–M4, 1 heart-pulse escape wheel, 3 mechanism wheels, 5 static flesh-jammed / cover-buried broken-tooth fossils — **zero floating orphans**) |
| Edge Reach (All 4 Quadrants) | Top-Left: `27.4 mm` top / `46.0 mm` left; Top-Right: `49.3 mm` top / `81.0 mm` right (beside Throat); Bot-Left: `49.0 mm` left / `46.0 mm` bottom; Bot-Right: `47.0 mm` right / `29.7 mm` bottom |
| Verified Meshing Pairs | **110** same-plane involute meshes + **9** coaxial cross-plane transfers |
| Max Center-Distance Error | **0.00006 mm** (target `< 0.01 mm`) |
| Min Non-Meshing Clearance | **1.60 mm** (target `>= 1.50 mm`) |
| Keep-Out Zone Clearances | **100% PASS** — clears W15 Ribcage/Heart, W9 Bellows/Crank/Voice Machine, Exiled Throat, LD2450 Radar Window `(435..480, 555..610)`, W11 Pipe Highway/Drip Gutter/Throat Valve, Lung P2 relief, Eyes 0/2/4 |
| Lightening Cutouts (W29) | Auto-spokes on gears `r_f >= 20 mm` (Z>=22 m=2.0) and circular lightening holes on `r_f >= 13 mm` (Z>=16 m=2.0) |
| Unique Validated STLs | **54** files (**257** total print instances incl. flywheel, needle valve, 3-wheel tumbling counter, slip clutches & standoffs) |
| Manifold & A1 Mini Validation | **54 / 54 PASS** (`is_watertight=True`, `is_volume=True`, all `<= 180x180x180 mm`) |
| Print Plates (Bambu Lab A1 Mini) | **15 plates** (`layout/print_plates_a1_mini.png`) |

---

## 2. Module Choices & Tooth Profile Geometry

All involute gears follow **ISO 53 / DIN 867** with a **20 deg pressure angle** and transverse module `m`:

- **`m = 2.5 mm`** (Train M1 primary drive): Heavy, visually commanding teeth around `M1_01_big_drive` at `(308, 195)` (`Z=32`, OD 85 mm), clearing the W15 Ribcage right edge (`X<=262`).
- **`m = 2.0 mm`** (main field, trapped eye, REV4 occluder rear ring, worm set): Optimal strength-to-detail balance for a 0.4 mm FDM nozzle (~4.0 mm tooth height).
- **`m = 1.5 mm` / HTD-3M** (1 pulley): Disengaged throat voice pulley (`MECH_voice_pulley`, 18T) at `(818, 250)`, directly adjacent to the W9 Voice Machine (`X=832..914, Y=224..296`).
- **Bellows Crank Duplicate Resolved**: W5's duplicate `M2_01_bellows_crank` (`anchor_bellows_crank_m2.0_z30_p.stl`) has been **removed from W5**. The lung bellows crank at canonical `(430, 280)` is owned exclusively by **W9** (`A04` + `A05`, standardized on `m=2.0 Z=30 / Z=15`, driven by the dedicated 12 V lung gearmotor on TB6612).
- **Herringbone (`+/-20 deg` helix angle)** is used on all continuous trains for quiet, zero-axial-thrust operation. Every active gear train is verified bipartite (`+1/-1` helix alternation).

---

## 3. Motor Assignments, Canonical Positions & W22 Stepper Architecture

Per `docs/DECISIONS.md` (W22 community validation) and `docs/INTEGRATION.md`, all four continuous light gear trains (**M1–M4**) are standardized on **28BYJ-48 5 V brushless-life unipolar steppers** (19 mm body depth — fits cleanly inside the 30 mm rear cavity, zero brush wear, near-silent at 5–15 RPM, driven via ULN2003 driver boards). The dedicated **12 V lung gearmotor** (W9) and **12 V Kamoer peristaltic pump** (W11) run on the 2x TB6612FNG channels (4 total DC channels — plenty of margin).

| Motor / Actuator | Spec (Rear Cavity, 19 mm deep) | Canonical Shaft `(X, Y)` Y-down | Shaft & Pinion | Anchor / Key Driven Nodes |
|---|---|---|---|---|
| **Motor M1** | 28BYJ-48 5 V stepper + ULN2003 | `(289.1, 143.2)` | 5 mm double-flat (`pinion_28BYJ_m2.5_z12_n_t7.stl`) | `M1_01_big_drive` `(308, 195)` m=2.5 Z=32 + left-mid cluster (16 gears) |
| **Motor M2** | 28BYJ-48 5 V stepper + ULN2003 | `(469.6, 220.3)` | 5 mm double-flat (`pinion_28BYJ_m2.0_z14_n_t7.stl`) | `M2_02_trapped_eye` `(505, 250)` Z=32 + upper-center field (14 gears) |
| **Motor M3** | 28BYJ-48 5 V stepper + ULN2003 | `(717.6, 189.6)` | 5 mm double-flat (`pinion_28BYJ_m2.0_z12_n_t7.stl`) | `M3_01_rev4_occluder` `(795, 330)` + upper-right cluster + Plane 0 south branch to `MECH_cam_tapper` `(663.2, 488.6)` (19 gears) |
| **Motor M4** | 28BYJ-48 5 V stepper + ULN2003 | `(47.9, 110.0)` | 5 mm double-flat -> `mech_worm_screw_m2.stl` | `M4_01_worm_wheel` `(75, 110)` Z=20 + upper-left slow cluster (5 gears, clears W15 Ribcage `Y>=172`) |
| **Heart Pulse** | SG90 / MG90S micro-servo (PCA9685) | `(280.0, 279.0)` pivot | Wire linkage to `mech_escapement_anchor.stl` | `HEART_01_escapement` `(280, 310)` 15T escape wheel (1 tooth/beat) |

---

## 4. R3-B9 Pinch-Safety Friction Slip-Clutch Hubs

To eliminate finger-pinch risk on exposed front-facing / high-torque gears (REVIEW_R3 blocker **R3-B9**), a 3-piece printable spring-loaded friction-slip clutch kit is included for the 3 highest-risk gears:

1. **`M1_01_big_drive`** (`(308, 195)`, Ø85 mm hero gear) — `slip_clutch_flange_m4.stl` + 2x `slip_clutch_tpu_pad_24mm.stl` + `slip_clutch_spring_cap_m4.stl`
2. **`M3_01_rev4_occluder`** (`(795, 330)`, exposed wide-tooth eye occluder) — `slip_clutch_flange_m4.stl` + 2x `slip_clutch_tpu_pad_24mm.stl` + `slip_clutch_spring_cap_m4.stl`
3. **`W9_A04_crank_gear`** (`(430, 280)`, highest-torque 12 V lung gearmotor crank) — `slip_clutch_flange_6mmD.stl` + 2x `slip_clutch_tpu_pad_24mm.stl` + `slip_clutch_spring_cap_m4.stl`

**Assembly & Tuning**: Sandwich the gear web between two 2 mm TPU 95A pads (or 2 mm craft-felt washers cut using the pad as template), seat a 7 mm OD M4 compression spring inside `slip_clutch_spring_cap_m4.stl`, and tighten an M4 nyloc nut until the gear drives reliably under normal load (~0.15–0.35 N·m) yet slips cleanly when stopped by a bare finger.

![3D Previews of Key Gears, 28BYJ Pinion & Slip Clutches](renders/preview_gears_and_pinions.png)

---

## 5. Auxiliary Mechanisms (Canonical Y-Down Coordinates)

1. **Heart-Pulse Ratchet & Escapement** — `(280.0, 310.0)`, Plane 2: `mech_escape_wheel_15t.stl` + `mech_escapement_anchor.stl` pivoted at `(280.0, 279.0)`.
2. **Cam-Tapper (Flesh P-b Tapper)** — `(663.2, 488.6)`, Plane 2 coaxial on `M3_18_cam_drive`: `mech_cam_lobe_2l.stl` + `mech_cam_follower_arm.stl` directly tapping **Flesh P-b `(655, 500)`**.
3. **Worm + Helical Worm Wheel Set (20:1)** — `(75.0, 110.0)`, Plane 1: `mech_worm_screw_m2.stl` at `(47.9, 110.0)` in `mech_worm_bracket.stl` (moved up from Y=310 to clear W15 Ribcage `Y=172..322`).
4. **Printable Roller Chain & Sprockets** — `(665.0, 552.0)` to `(801.0, 542.0)`, Plane 2: 2x `mech_sprocket_12t_p8.stl` + 46x `mech_chain_link_8mm.stl`.
5. **Disengaged Throat Voice Pulley** — `(818.0, 250.0)`, Plane 2: `mech_voice_pulley_18t_htd3m.stl` aligned to the W9 Voice Machine (`X=832..914, Y=224..296`).
6. **Flesh-Jammed & Cover-Buried Fossil Gears (Zero Floating Orphans)** — `STATIC_01_jammed_flesh` `(255.0, 395.0)` (P-d flesh), `STATIC_02_jammed_right` `(700.0, 210.0)` (upper-right flesh), `STATIC_03_cp1_fossil` `(118.0, 368.0)` (half-buried under `CP-1` cutout), `STATIC_04_pc_fossil` `(178.0, 540.0)` (crushed inside `P-c` bottom-left spill), and `STATIC_05_pb_fossil` `(635.0, 495.0)` (crushed inside `P-b` lower-right flesh) — all with 3 intentionally stripped teeth.
7. **Upper-Zone Weighted Spoked Flywheel (W29)** — `(581.7, 69.3)`, Plane 2 coaxial on `M2_23_top_edge_r`: `mech_flywheel_spoked_d72.stl` (Ø72 mm, 6 spokes, 12 rim balance dimples). Crowds within `33 mm` of the top frame rebate (`FP-1` frame-pressure zone).
8. **Inline Capillary Needle Valve (W29)** — `(318.0, 548.0)`, Plane 2: `mech_needle_valve_body.stl` + `mech_needle_valve_knob.stl` regulating the 4 mm silicone capillary bottom-edge return loop between Lung Small and the pump return.
9. **3-Wheel Mechanical Tumbling Counter (W29)** — `(560.0, 546.0)`, Plane 2: `mech_tumbling_counter_frame.stl` + 3× `mech_tumbling_counter_wheel.stl` mounted in the lower-center void, ticked silently by the adjacent M3 south-branch gear (`M3_34_p1_bc3`).

---

## 6. Programmatic Mesh Verification Table (All 42 Meshes)

| Gear A | Gear B | Plane | Module | Teeth (A/B) | Target CD (mm) | Actual CD (mm) | Error (mm) | Helix Pair |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `M1_01_big_drive` | `M1_00_motor_pinion` | P1 | 2.5 | 32 / 12 | 55.150 | 55.150 | 0.00005 | `+1/-1` |
| `M1_01_big_drive` | `M1_02_heavy_upper` | P1 | 2.5 | 32 / 20 | 65.150 | 65.150 | 0.00004 | `+1/-1` |
| `M1_02_heavy_upper` | `M1_03_heavy_top` | P1 | 2.5 | 20 / 16 | 45.150 | 45.150 | 0.00000 | `-1/+1` |
| `M1_02_heavy_upper` | `M1_04_heavy_left` | P1 | 2.5 | 20 / 22 | 52.650 | 52.650 | 0.00002 | `-1/+1` |
| `M1_05_p0_hub` | `M1_06_ul_core` | P0 | 2.0 | 18 / 24 | 42.150 | 42.150 | 0.00002 | `+1/-1` |
| `M1_06_ul_core` | `M1_07_ul_w` | P0 | 2.0 | 24 / 18 | 42.150 | 42.150 | 0.00001 | `-1/+1` |
| `M1_07_ul_w` | `M1_08_ul_nw` | P0 | 2.0 | 18 / 16 | 34.150 | 34.150 | 0.00000 | `+1/-1` |
| `M1_06_ul_core` | `M1_09_ul_e` | P0 | 2.0 | 24 / 20 | 44.150 | 44.150 | 0.00000 | `-1/+1` |
| `M1_09_ul_e` | `M1_10_ul_ne` | P0 | 2.0 | 20 / 18 | 38.150 | 38.150 | 0.00003 | `+1/-1` |
| `M1_10_ul_ne` | `M1_11_top_mid` | P0 | 2.0 | 18 / 22 | 40.150 | 40.150 | 0.00004 | `-1/+1` |
| `M1_01_big_drive` | `M1_12_mid_l` | P1 | 2.5 | 32 / 16 | 60.150 | 60.150 | 0.00003 | `+1/-1` |
| `M1_14_p2_accent1` | `M1_15_p2_accent2` | P2 | 2.0 | 14 / 18 | 32.150 | 32.150 | 0.00003 | `-1/+1` |
| `M2_02_trapped_eye` | `M2_00_motor_pinion` | P1 | 2.0 | 32 / 14 | 46.150 | 46.150 | 0.00001 | `+1/-1` |
| `M2_02_trapped_eye` | `M2_03_up_mid` | P1 | 2.0 | 32 / 16 | 48.150 | 48.150 | 0.00002 | `+1/-1` |
| `M2_03_up_mid` | `M2_04_up_top` | P1 | 2.0 | 16 / 22 | 38.150 | 38.150 | 0.00002 | `-1/+1` |
| `M2_04_up_top` | `M2_05_up_left` | P1 | 2.0 | 22 / 18 | 40.150 | 40.150 | 0.00002 | `+1/-1` |
| `M2_04_up_top` | `M2_06_up_right` | P1 | 2.0 | 22 / 20 | 42.150 | 42.150 | 0.00001 | `+1/-1` |
| `M2_06_up_right` | `M2_07_up_far_r` | P1 | 2.0 | 20 / 18 | 38.150 | 38.150 | 0.00001 | `-1/+1` |
| `M2_05_up_left` | `M2_08_up_far_l` | P1 | 2.0 | 18 / 20 | 38.150 | 38.150 | 0.00002 | `-1/+1` |
| `M2_09_p0_top1` | `M2_10_p0_top2` | P0 | 2.0 | 18 / 24 | 42.150 | 42.150 | 0.00006 | `+1/-1` |
| `M2_09_p0_top1` | `M2_11_p0_top3` | P0 | 2.0 | 18 / 22 | 40.150 | 40.150 | 0.00004 | `+1/-1` |
| `M2_11_p0_top3` | `M2_12_p0_top4` | P0 | 2.0 | 22 / 18 | 40.150 | 40.150 | 0.00002 | `-1/+1` |
| `M2_13_p2_front` | `M2_14_p2_front2` | P2 | 2.0 | 14 / 18 | 32.150 | 32.150 | 0.00002 | `+1/-1` |
| `M3_01_rev4_occluder` | `M3_02_occ_driver` | P1 | 2.0 | 24 / 14 | 38.150 | 38.150 | 0.00002 | `+0/+0` |
| `M3_03_p0_bridge` | `M3_04_c660_e` | P0 | 2.0 | 22 / 22 | 44.150 | 44.150 | 0.00001 | `+1/-1` |
| `M3_04_c660_e` | `M3_05_c660_core` | P0 | 2.0 | 22 / 26 | 48.150 | 48.150 | 0.00005 | `-1/+1` |
| `M3_05_c660_core` | `M3_00_motor_pinion` | P0 | 2.0 | 26 / 12 | 38.150 | 38.150 | 0.00000 | `+1/-1` |
| `M3_05_c660_core` | `M3_06_c660_nw` | P0 | 2.0 | 26 / 20 | 46.150 | 46.150 | 0.00002 | `+1/-1` |
| `M3_06_c660_nw` | `M3_07_c660_top` | P0 | 2.0 | 20 / 22 | 42.150 | 42.150 | 0.00001 | `-1/+1` |
| `M3_04_c660_e` | `M3_08_c660_ne` | P0 | 2.0 | 22 / 20 | 42.150 | 42.150 | 0.00002 | `-1/+1` |
| `M3_08_c660_ne` | `M3_09_ur_high` | P0 | 2.0 | 20 / 18 | 38.150 | 38.150 | 0.00002 | `+1/-1` |
| `M3_09_ur_high` | `M3_10_ur_far` | P0 | 2.0 | 18 / 16 | 34.150 | 34.150 | 0.00005 | `-1/+1` |
| `M3_11_p1_top1` | `M3_12_p1_top2` | P1 | 2.0 | 18 / 22 | 40.150 | 40.150 | 0.00002 | `-1/+1` |
| `M3_12_p1_top2` | `M3_13_p1_top3` | P1 | 2.0 | 22 / 16 | 38.150 | 38.150 | 0.00000 | `+1/-1` |
| `M3_03_p0_bridge` | `M3_14_south1` | P0 | 2.0 | 22 / 22 | 44.150 | 44.150 | 0.00005 | `+1/-1` |
| `M3_14_south1` | `M3_15_south2` | P0 | 2.0 | 22 / 24 | 46.150 | 46.150 | 0.00002 | `-1/+1` |
| `M3_15_south2` | `M3_16_south3` | P0 | 2.0 | 24 / 22 | 46.150 | 46.150 | 0.00002 | `+1/-1` |
| `M3_16_south3` | `M3_17_south4` | P0 | 2.0 | 22 / 20 | 42.150 | 42.150 | 0.00004 | `-1/+1` |
| `M3_17_south4` | `M3_18_cam_drive` | P0 | 2.0 | 20 / 22 | 42.150 | 42.150 | 0.00002 | `+1/-1` |
| `M4_02_p0_slow1` | `M4_03_p0_slow2` | P0 | 2.0 | 16 / 20 | 36.150 | 36.150 | 0.00001 | `+1/-1` |
| `M4_03_p0_slow2` | `M4_04_p0_slow3` | P0 | 2.0 | 20 / 16 | 36.150 | 36.150 | 0.00002 | `-1/+1` |
| `M4_02_p0_slow1` | `M4_05_p0_slow4` | P0 | 2.0 | 16 / 18 | 34.150 | 34.150 | 0.00001 | `+1/-1` |

---

## 7. Validated STL Inventory (50 Unique Files, 183 Print Instances)

| STL Filename | Qty | Bounding Box (mm) | Faces | Manifold & A1 Mini |
|---|---:|---|---:|---|
| `anchor_rev4_occluder_5t_z24.stl` | 1 | 79.1 x 83.2 x 8.0 | 3996 | PASS |
| `anchor_trapped_eye_m2.0_z32_p.stl` | 1 | 68.0 x 68.0 x 7.0 | 23936 | PASS |
| `gear_hb_m2.0_z14_n_t5_b4.2.stl` | 1 | 32.0 x 31.8 x 5.0 | 12344 | PASS |
| `gear_hb_m2.0_z14_p_t5_b4.2.stl` | 1 | 32.0 x 31.8 x 5.0 | 11784 | PASS |
| `gear_hb_m2.0_z16_n_t7_b4.2.stl` | 3 | 36.0 x 36.0 x 7.0 | 15360 | PASS |
| `gear_hb_m2.0_z16_p_t7_b4.2.stl` | 3 | 36.0 x 36.0 x 7.0 | 14784 | PASS |
| `gear_hb_m2.0_z18_n_t5_b4.2.stl` | 1 | 40.0 x 39.8 x 5.0 | 15744 | PASS |
| `gear_hb_m2.0_z18_n_t7_b4.2.stl` | 5 | 40.0 x 39.9 x 7.0 | 15744 | PASS |
| `gear_hb_m2.0_z18_p_t5_b4.2.stl` | 1 | 40.0 x 39.8 x 5.0 | 15096 | PASS |
| `gear_hb_m2.0_z18_p_t7_b4.2.stl` | 5 | 40.0 x 39.9 x 7.0 | 15096 | PASS |
| `gear_hb_m2.0_z20_n_t7_b4.2.stl` | 3 | 44.0 x 44.0 x 7.0 | 18052 | PASS |
| `gear_hb_m2.0_z20_p_t7_b4.2.stl` | 4 | 44.0 x 44.0 x 7.0 | 17332 | PASS |
| `gear_hb_m2.0_z22_n_t7_b4.2.stl` | 5 | 48.0 x 47.9 x 7.0 | 19780 | PASS |
| `gear_hb_m2.0_z22_p_t7_b4.2.stl` | 5 | 48.0 x 47.9 x 7.0 | 18988 | PASS |
| `gear_hb_m2.0_z24_n_t7_b4.2.stl` | 2 | 52.0 x 52.0 x 7.0 | 21412 | PASS |
| `gear_hb_m2.0_z24_p_t7_b4.2.stl` | 1 | 52.0 x 52.0 x 7.0 | 20212 | PASS |
| `gear_hb_m2.0_z26_p_t7_b4.2.stl` | 1 | 56.0 x 55.9 x 7.0 | 22354 | PASS |
| `gear_hb_m2.5_z16_n_t7_b4.2.stl` | 1 | 45.0 x 45.0 x 7.0 | 14016 | PASS |
| `gear_hb_m2.5_z16_p_t7_b4.2.stl` | 1 | 45.0 x 45.0 x 7.0 | 13440 | PASS |
| `gear_hb_m2.5_z20_n_t7_b4.2.stl` | 1 | 55.0 x 55.0 x 7.0 | 18052 | PASS |
| `gear_hb_m2.5_z22_p_t7_b4.2.stl` | 1 | 60.0 x 59.9 x 7.0 | 18828 | PASS |
| `gear_hb_m2.5_z32_p_t7_b5.2.stl` | 1 | 85.0 x 85.0 x 7.0 | 24292 | PASS |
| `gear_jammed_broken_m2.0_z22.stl` | 1 | 48.0 x 47.7 x 7.0 | 2428 | PASS |
| `gear_jammed_broken_m2.0_z26.stl` | 1 | 56.0 x 55.7 x 7.0 | 2764 | PASS |
| `gear_spur_m2.0_z14_0_t7_b4.2.stl` | 1 | 32.0 x 31.4 x 7.0 | 1368 | PASS |
| `gear_spur_m2.0_z22_0_t7_b4.2.stl` | 2 | 48.0 x 47.7 x 7.0 | 2620 | PASS |
| `gear_spur_m2.0_z24_0_t7_b4.2.stl` | 2 | 52.0 x 52.0 x 7.0 | 2788 | PASS |
| `gear_spur_m2.0_z26_0_t7_b4.2.stl` | 1 | 56.0 x 55.7 x 7.0 | 2956 | PASS |
| `gear_spur_m2.0_z28_0_t7_b4.2.stl` | 1 | 60.0 x 60.0 x 7.0 | 2740 | PASS |
| `mech_escape_wheel_15t.stl` | 1 | 43.8 x 43.8 x 7.0 | 1030 | PASS |
| `mech_sprocket_12t_p8.stl` | 2 | 33.6 x 33.6 x 6.5 | 1312 | PASS |
| `mech_voice_pulley_18t_htd3m.stl` | 1 | 22.2 x 22.2 x 9.7 | 1512 | PASS |
| `mech_worm_wheel_m2.0_z20.stl` | 1 | 44.0 x 44.0 x 7.0 | 9172 | PASS |
| `pinion_28BYJ_m2.0_z12_n_t7.stl` | 1 | 28.0 x 28.0 x 14.5 | 12936 | PASS |
| `pinion_28BYJ_m2.0_z14_n_t7.stl` | 1 | 32.0 x 31.9 x 14.5 | 13832 | PASS |
| `pinion_28BYJ_m2.5_z12_n_t7.stl` | 1 | 35.0 x 35.0 x 14.5 | 11928 | PASS |
| `mech_escapement_anchor.stl` | 1 | 38.8 x 47.2 x 8.0 | 544 | PASS |
| `mech_cam_lobe_2l.stl` | 1 | 28.7 x 30.8 x 9.0 | 640 | PASS |
| `mech_cam_follower_arm.stl` | 1 | 55.2 x 14.5 x 8.0 | 502 | PASS |
| `mech_worm_screw_m2.stl` | 1 | 17.6 x 17.6 x 34.0 | 17288 | PASS |
| `mech_worm_bracket.stl` | 1 | 45.2 x 26.0 x 18.5 | 654 | PASS |
| `mech_chain_link_8mm.stl` | 46 | 12.7 x 8.6 x 5.2 | 430 | PASS |
| `pinion_28BYJ_clamp_m2.0_z12_n.stl` | 1 | 28.0 x 28.0 x 14.5 | 12928 | PASS |
| `slip_clutch_flange_m4.stl` | 2 | 26.0 x 26.0 x 7.0 | 1004 | PASS |
| `slip_clutch_flange_6mmD.stl` | 1 | 32.0 x 32.0 x 7.0 | 928 | PASS |
| `slip_clutch_tpu_pad_24mm.stl` | 6 | 24.0 x 24.0 x 2.0 | 742 | PASS |
| `slip_clutch_spring_cap_m4.stl` | 3 | 25.8 x 24.0 x 6.5 | 1074 | PASS |
| `spacer_p0_h1.5mm_m4.stl` | 22 | 12.0 x 12.0 x 1.6 | 288 | PASS |
| `spacer_p1_h14.5mm_m4.stl` | 24 | 12.0 x 12.0 x 14.5 | 432 | PASS |
| `spacer_p2_h26.5mm_m4.stl` | 8 | 12.0 x 12.0 x 26.5 | 432 | PASS |
