# Print Package Regeneration Notes (Worker W27)

**Branch:** `w27-print-regen`  
**Scope:** Full regeneration of `print/` (`INVENTORY.md`, `inventory.csv`, `PLATES.md`, `plates/plate_XX.{3mf,svg,json}`, `plates/plates_summary.json`, `scripts/print_pipeline.py`) and `PRINTING.md` against current `main` (post W8b organs, W15 ribcage, W23 mechanics/hydraulics, W24 structure, W26 real-materials/art-direction).

---

## 1. Before vs. After Totals (1-of-Each Unique Printable STL)

All estimates generated via **headless PrusaSlicer 2.4.0** (104/104 plates, zero volumetric fallbacks) with Bambu Lab A1 Mini conservative speeds/flow caps.

| Metric | Before (W12) | After (W27) | Delta |
|---|---:|---:|---:|
| **Total STLs catalogued** | 159 | **289** | +130 |
| **Printable plate-eligible STLs** | 154 | **241** | +87 |
| **Excluded STLs (documented)** | 5 | **48** | +43 |
| **Watertight / Manifold** | 159 / 159 | **289 / 289** | 100% PASS |
| **Total A1 Mini build plates** | 35 | **104** | **+69** |
| **Total est. print time** | 198h 38m (198.6 h) | **427h 31m (427.5 h)** | +228h 53m |
| **Total est. filament** | 2,417.7 g (2.42 kg) | **5,717.3 g (5.72 kg)** | +3,299.6 g |
| **PLA+ (plates / parts / g / spools)** | 13 / 72 / 940.4 g / 2 | **29 / 92 / 2,333.2 g / 3** | +16 pl, +1,392.8 g, +1 spool |
| **PETG (plates / parts / g / spools)** | 19 / 70 / 1,402.3 g / 2 | **69 / 135 / 3,305.1 g / 4** | +50 pl, +1,902.8 g, +2 spools |
| **TPU 95A (plates / parts / g / spools)** | 3 / 12 / 75.0 g / 1 | **6 / 14 / 79.0 g / 1** | +3 pl, +4.0 g, 0 spools |

### Primary Drivers of Plate Count Growth (35 → 104)
1. **W24 Structure (`+44 plates`):** Replaced 5 placeholder layer-plate tiles with all **48 custom tiles** (`plate1_r0_c0..plate2_r3_c5`, each 148.3 × 146.5 mm → 1 per A1 Mini plate), plus 5 bearing carriers, split `electronics_tray_logic`/`power`, and 4 frame adapter parts.
2. **W8b Organs + W15 Ribcage (`+22 plates`, Phase 4 `plate_71`–`plate_92`):** Previously 0 plates; now includes Heart mould, Small Lung L mould, split Big Lung R mould, 4× two-part flesh press moulds (F1–F4), PETG lung backing plates & clamp collars, and canonical W15 ribcage mechanics (`spine_plate`, `rocker_B`, `comb_R5_R7`, `cam_stack`, `clamp_shoe_TPU`, etc.).
3. **Bugfix in `print_pipeline.py` packer & TPU profile isolation (`+4 plates`):** Fixed a pre-existing shelf-packing bug where tight-fit parts (>172 mm, e.g. `A02_bellows_base_frame_petg`, `A03_bellows_moving_platen_petg`, `lung_R_big_clamp_collar`) were centered on the bed without marking the plate full, causing subsequent parts to overlap them (now solo on `plate_88`, `plate_93`, `plate_94`), and separated thin-wall 0%-infill `07_pulse_bulb_tpu` onto its own plate (`plate_104`) so Phase 6 gasket settings never override it (0 overlaps verified across all 104 plates).

---

## 2. Booklet Appendix Consistency Check (For Orchestrator — `booklet/` NOT Edited)

Per W27 instructions, `booklet/` was **not modified**. However, the regenerated print package changes plate numbering and totals **significantly**, so `booklet/` now has stale references that should be refreshed if/when the booklet is rebuilt:

1. **Appendix A (`booklet/chapters_b.py`):** Dynamically reads `print/plates/plates_summary.json`! Simply re-running `python3 booklet/build_booklet.py` will automatically update Appendix A's plate table and totals from **35 plates / 159 STLs / 198h 38m / 2,417.7 g** to **104 plates / 289 STLs / 427h 31m / 5,717.3 g**.
2. **Hard-coded plate number citations in `booklet/chapters_a.py` and `booklet/chapters_b.py` (need manual update before rebuilding PDF):**
   - `chapters_a.py:74`: says `"before printing 35 plates"` → now **104 plates** (1-of-each unique STL).
   - `chapters_a.py:403`: cites `plate_26`–`plate_29` for Phase 5 Pneumatics → now **`plate_93`–`plate_97`**.
   - `chapters_a.py:449`: says `"full-size Heart & Lung mould STLs (W8) are not yet shipped in print/plates/"` → **now shipped in `plate_71`–`plate_86`** (plus PETG lung backing/collars & ribcage in `plate_87`–`plate_92`).
   - `chapters_a.py:515`: cites `plate_30`–`plate_35` for Phase 6 Hydraulics → now **`plate_98`–`plate_104`**.
   - `chapters_b.py:64,90,101,105`: cites `plate_23`–`plate_25` for Phase 3 Eyes → now **`plate_68`–`plate_70`** (`hidden_swing_arm.stl` is on `plate_68`).
   - `chapters_b.py:417`: exclusion callout lists `french_cleat_*`, `ASM_*`, `B05`, `01_clamp_thumbscrew_m3` — can be expanded to also mention `B01`, printed rib arms `rib_R4..R7`, `mech_chain_link_8mm`/`mech_sprocket_12t_p8`, silicone `*_master*.stl` refs, and superseded alt-branch ribcage STLs.

---

## 3. Validation Results

- **STL Mesh Integrity:** `289 / 289` watertight & consistent winding (`trimesh`).
- **A1 Mini 180 × 180 × 180 mm Bed Fit:** `241 / 241` printable parts fit within 180 mm cube (the only >180 mm STL in the repo is the excluded reference assembly `ASM_lung_drive_complete.stl` at 273.0 × 252.7 × 31.0 mm).
- **Plate Bounds & Overlap Verification:** `104 / 104` plates pass strict `[0, 180]` XY/Z bounds check, `0` pairwise part overlaps, `104 / 104` valid `.3mf` Core archives (`3D/3dmodel.model`), `104 / 104` `.svg` & `.json` exports, `104 / 104` headless `prusa-slicer` estimates.

---

## 4. Complete Exclusions List (48 STLs Catalogued, Excluded from Plates)

| Category | Count | Files | Reason |
|---|---:|---|---|
| **Real-Materials W26/R2 (`RM-1`–`RM-6`)** | 9 | `B05_voice_slipped_belt_tpu.stl`, `B01_voice_chassis_base_petg.stl`, `01_clamp_thumbscrew_m3.stl`, `rib_R4_largest_clamp.stl`, `rib_R5.stl`, `rib_R6.stl`, `rib_R7_bent_misfit.stl`, `mech_chain_link_8mm.stl`, `mech_sprocket_12t_p8.stl` | Replaced by real Ø55×3 mm rubber O-ring (`RM-2`), steel plate `CP-3` (`RM-6`), blackened M3/M4 socket bolts (`RM-5`), cold-bent 6.3 mm mild steel rod (`RM-1`), and real steel chain + matched pulley/sprocket (`RM-3`). |
| **Safety-Excluded Wall Cleats** | 2 | `french_cleat_board.stl`, `french_cleat_wall.stl` | Printed cleats creep under 10–14 kg in Brisbane heat; use Bunnings Hangman 45 kg aluminium French cleat. |
| **Reference Assemblies** | 2 | `ASM_lung_drive_complete.stl`, `ASM_throat_voice_complete.stl` | Full-assembly reference visualisations (`ASM_lung_drive_complete` is 273 × 253 mm). |
| **Superseded Alt W15 Ribcage Branch** | 14 | `actuator_bar.stl`, `endstop_bumper.stl`, `pivot_clevis.stl`, `reduction_rocker.stl`, `rib_01_upper.stl`, `rib_02_main_clamp.stl`, `rib_03_mid.stl`, `rib_04_bent_misfit.stl`, `ribcage_backplate.stl`, `servo_dual_cam.stl`, `servo_mount_rear.stl`, `spring_compliance_stage.stl`, `takeover_clamp_arm.stl`, `takeover_clamp_pad.stl` | Merge artifacts from `origin/w15-ribcage-devin` OpenSCAD variant, superseded by canonical `src/ribcage.py` set in `RIBCAGE.md` & `REAL_MATERIALS.md` (`rib_01..04` also replaced by `RM-1` steel rod). |
| **Silicone Organ Master References** | 12 | `F1_web_master.stl`, `F2_gearcap_master.stl`, `F3_fatpad_master.stl`, `F4_drape_master.stl`, `heart_master_hollow_6mm.stl`, `heart_master_solid.stl`, `lung_L_small_master_{hollow_2p5mm,hollow_3p0mm,solid}.stl`, `lung_R_big_master_{hollow_2p5mm,hollow_3p0mm,solid}.stl` | Cast silicone organ geometry references — print the casting moulds (`moulds_*`, `*_press_mould_*`) instead. |
| **Optional Alternate Mould Lids** | 7 | `heart_mould_lid_solid.stl`, `lung_L_small_mould_lid_{core3p0,solid}.stl`, `lung_R_big_mould_lid_{core3p0,solid}_{A_top,B_bottom}.stl` | Default schedule prints primary hollow moulds (heart 6 mm, lungs 2.5 mm); `core3p0` lids are Gate-G2 fallbacks only. |
| **Legacy Duplicate STL** | 1 | `cad/structure/03_rear_cavity/electronics_tray.stl` | Byte-for-byte duplicate of `electronics_tray_logic.stl` (W24 split into logic + power trays). |
| **Optional Fit-Check Proxy** | 1 | `cad/ribcage/stl/heart_proxy_fitcheck.stl` | Optional 283 cm³ dry-fit ellipsoid proxy (`RIBCAGE.md` §3); omitted now that W8b heart mould exists. |

> **Pending User Decision (Kept Plated):** The 4 Trapped Eye STLs (`trapped_housing`, `trapped_rear_plate`, `eyeball_24mm_trapped`, `anchor_trapped_eye_m2.0_z32_p`) remain plated and flagged `OPTIONAL_PENDING_USER_CONFIRM` until the user confirms the W26/R2 4-eye default.
