# Master Print Inventory — HUMAN ON DISPLAY (Bambu Lab A1 Mini)

- **Total STLs catalogued:** 292
- **Plate-eligible printable parts:** 216
- **Excluded from build plates (real-materials, reference, superseded, optional):** 76
- **Watertight / Manifold:** 292 / 292
- **Oversize (>180 mm cube, needs split/redesign):** 1
- **Flagged parts (safety, integration, reference, exclusion, or fit notes):** 96

## Flagged Parts Requiring Attention

| File | Dimensions (mm) | Bed Fit | Watertight | Flags |
|---|---|---|---|---|
| `cad/eyes/stl/eyeball_24mm_gimbal.stl` | 23.91×25.69×20.17 | OK | PASS | VERIFY_CABOCHON: Confirm 25mm glass cabochon dome (W3) fits 24mm eyeball socket |
| `cad/eyes/stl/eyeball_24mm_hidden.stl` | 23.98×23.98×22.17 | OK | PASS | VERIFY_CABOCHON: Confirm 25mm glass cabochon dome (W3) fits 24mm eyeball socket |
| `cad/eyes/stl/eyeball_24mm_trapped.stl` | 24.69×23.91×20.17 | OK | PASS | VERIFY_CABOCHON: Confirm 25mm glass cabochon dome (W3) fits 24mm eyeball socket; OPTIONAL_PENDING_USER_CONFIRM: W26/R2 recommends cutting Trapped Eye (4-eye default) pending user confirmation; kept plated until confirmed |
| `cad/eyes/stl/trapped_housing.stl` | 44.0×52.0×35.0 | OK | PASS | OPTIONAL_PENDING_USER_CONFIRM: W26/R2 recommends cutting Trapped Eye (4-eye default) pending user confirmation; kept plated until confirmed |
| `cad/eyes/stl/trapped_rear_plate.stl` | 44.0×54.0×17.5 | OK | PASS | OPTIONAL_PENDING_USER_CONFIRM: W26/R2 recommends cutting Trapped Eye (4-eye default) pending user confirmation; kept plated until confirmed |
| `cad/gears/stl/anchor_trapped_eye_m2.0_z32_p.stl` | 68.0×68.0×7.0 | OK | PASS | OPTIONAL_PENDING_USER_CONFIRM: W26/R2 recommends cutting Trapped Eye (4-eye default) pending user confirmation; kept plated until confirmed |
| `cad/gears/stl/mech_chain_link_8mm.stl` | 12.68×8.6×5.2 | OK | PASS | EXCLUDED_REAL_MATERIALS_RM3: Printed PLA chain links replaced (W26/R2) by real steel chain (docs/REAL_MATERIALS.md RM-3) |
| `cad/gears/stl/mech_sprocket_12t_p8.stl` | 33.63×33.63×6.5 | OK | PASS | EXCLUDED_REAL_MATERIALS_RM3: 8.0mm-pitch printed sprocket incompatible with 2mm jack / 12.7mm bike steel chain; use smooth V-grooved idler or matched-pitch sprocket (fallback only with mech_chain_link_8mm) |
| `cad/hydraulics/stl/01_clamp_thumbscrew_m3.stl` | 14.74×14.8×10.8 | OK | PASS | EXCLUDED_REAL_MATERIALS_RM5: Printed PETG thumbscrews replaced (W26/R2) by real blackened M3/M4 socket-head cap screws |
| `cad/hydraulics/stl/03_valve_body.stl` | 78.8×44.0×17.55 | OK | PASS | HYDRAULIC_SAFETY: Prop valve ONLY — never restrict live peristaltic series loop (W2) |
| `cad/hydraulics/stl/03_valve_bonnet.stl` | 30.0×30.0×18.0 | OK | PASS | HYDRAULIC_SAFETY: Prop valve ONLY — never restrict live peristaltic series loop (W2) |
| `cad/hydraulics/stl/03_valve_diaphragm_tpu.stl` | 30.0×30.0×2.6 | OK | PASS | HYDRAULIC_SAFETY: Prop valve ONLY — never restrict live peristaltic series loop (W2) |
| `cad/hydraulics/stl/03_valve_handwheel.stl` | 43.4×43.4×7.0 | OK | PASS | HYDRAULIC_SAFETY: Prop valve ONLY — never restrict live peristaltic series loop (W2) |
| `cad/hydraulics/stl/03_valve_stem.stl` | 11.2×11.2×26.3 | OK | PASS | HYDRAULIC_SAFETY: Prop valve ONLY — never restrict live peristaltic series loop (W2) |
| `cad/organs/stl/flesh/F1_web_master.stl` | 97.5×69.0×9.1 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/flesh/F2_gearcap_master.stl` | 89.7×81.6×11.36 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/flesh/F3_fatpad_master.stl` | 75.6×59.7×8.25 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/flesh/F4_drape_master.stl` | 75.6×78.6×9.13 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/heart/heart_master_hollow_6mm.stl` | 94.4×140.0×40.0 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/heart/heart_master_solid.stl` | 94.4×140.0×40.0 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/lungs/lung_L_small_master_hollow_2p5mm.stl` | 81.6×130.8×26.03 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/lungs/lung_L_small_master_hollow_3p0mm.stl` | 81.6×130.8×26.03 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/lungs/lung_L_small_master_solid.stl` | 81.6×130.8×26.03 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/lungs/lung_R_big_clamp_collar.stl` | 105.2×172.8×8.0 | TIGHT_FIT | PASS | TIGHT_FIT_NEAR_180MM_EDGE |
| `cad/organs/stl/lungs/lung_R_big_master_hollow_2p5mm.stl` | 103.6×171.2×30.02 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/lungs/lung_R_big_master_hollow_3p0mm.stl` | 103.6×171.2×30.02 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/lungs/lung_R_big_master_solid.stl` | 103.6×171.2×30.02 | OK | PASS | EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead |
| `cad/organs/stl/moulds_heart/heart_mould_block.stl` | 125.6×171.2×44.0 | OK | PASS | CASTING_GATE_G1: Mandatory wet-sand + filler-primer + matte clear sealer + Gate G1 cure-inhibition test before casting Ecoflex 00-30 (W26/R2 FABRICATION.md §1.2) |
| `cad/organs/stl/moulds_heart/heart_mould_lid_solid.stl` | 125.6×171.2×11.0 | OK | PASS | EXCLUDED_OPTIONAL_ALT_LID: Optional solid or 3.0mm Gate-G2 fallback lid — default schedule prints primary hollow moulds (heart 6mm, lungs 2.5mm) |
| `cad/organs/stl/moulds_lung_L_small/lung_L_small_mould_block.stl` | 112.8×162.0×30.04 | OK | PASS | CASTING_GATE_G1: Mandatory wet-sand + filler-primer + matte clear sealer + Gate G1 cure-inhibition test before casting Ecoflex 00-30 (W26/R2 FABRICATION.md §1.2) |
| `cad/organs/stl/moulds_lung_L_small/lung_L_small_mould_lid_core3p0.stl` | 112.8×162.0×29.03 | OK | PASS | EXCLUDED_OPTIONAL_ALT_LID: Optional solid or 3.0mm Gate-G2 fallback lid — default schedule prints primary hollow moulds (heart 6mm, lungs 2.5mm) |
| `cad/organs/stl/moulds_lung_L_small/lung_L_small_mould_lid_solid.stl` | 112.8×162.0×11.0 | OK | PASS | EXCLUDED_OPTIONAL_ALT_LID: Optional solid or 3.0mm Gate-G2 fallback lid — default schedule prints primary hollow moulds (heart 6mm, lungs 2.5mm) |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_block_A_top.stl` | 162.8×101.2×34.02 | OK | PASS | CASTING_GATE_G1: Mandatory wet-sand + filler-primer + matte clear sealer + Gate G1 cure-inhibition test before casting Ecoflex 00-30 (W26/R2 FABRICATION.md §1.2) |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_block_B_bottom.stl` | 162.8×101.2×34.02 | OK | PASS | CASTING_GATE_G1: Mandatory wet-sand + filler-primer + matte clear sealer + Gate G1 cure-inhibition test before casting Ecoflex 00-30 (W26/R2 FABRICATION.md §1.2) |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_lid_core3p0_A_top.stl` | 134.8×101.2×28.42 | OK | PASS | EXCLUDED_OPTIONAL_ALT_LID: Optional solid or 3.0mm Gate-G2 fallback lid — default schedule prints primary hollow moulds (heart 6mm, lungs 2.5mm) |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_lid_core3p0_B_bottom.stl` | 134.8×101.2×33.02 | OK | PASS | EXCLUDED_OPTIONAL_ALT_LID: Optional solid or 3.0mm Gate-G2 fallback lid — default schedule prints primary hollow moulds (heart 6mm, lungs 2.5mm) |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_lid_solid_A_top.stl` | 134.8×101.2×11.0 | OK | PASS | EXCLUDED_OPTIONAL_ALT_LID: Optional solid or 3.0mm Gate-G2 fallback lid — default schedule prints primary hollow moulds (heart 6mm, lungs 2.5mm) |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_lid_solid_B_bottom.stl` | 134.8×101.2×11.0 | OK | PASS | EXCLUDED_OPTIONAL_ALT_LID: Optional solid or 3.0mm Gate-G2 fallback lid — default schedule prints primary hollow moulds (heart 6mm, lungs 2.5mm) |
| `cad/pneumatics/stl/assemblies/ASM_lung_drive_complete.stl` | 273.03×252.73×31.0 | OVERSIZE_REDESIGN | PASS | REF_ASSEMBLY_DO_NOT_PRINT; OVERSIZE_EXCEEDS_180MM_CUBE (273.0x252.7x31.0mm) — REDESIGN/SPLIT REQUIRED |
| `cad/pneumatics/stl/assemblies/ASM_throat_voice_complete.stl` | 84.0×72.15×32.1 | OK | PASS | REF_ASSEMBLY_DO_NOT_PRINT |
| `cad/pneumatics/stl/lung_drive/A02_bellows_base_frame_petg.stl` | 174.0×163.0×28.0 | TIGHT_FIT | PASS | TIGHT_FIT_NEAR_180MM_EDGE |
| `cad/pneumatics/stl/lung_drive/A03_bellows_moving_platen_petg.stl` | 174.0×27.0×28.0 | TIGHT_FIT | PASS | TIGHT_FIT_NEAR_180MM_EDGE |
| `cad/pneumatics/stl/throat_voice/B01_voice_chassis_base_petg.stl` | 78.0×58.0×15.0 | OK | PASS | EXCLUDED_REAL_MATERIALS_RM6: Rounded printed tray omitted (W26/R2); bolt voice pulleys & reed box directly onto weathered steel plate CP-3 or board |
| `cad/pneumatics/stl/throat_voice/B05_voice_slipped_belt_tpu.stl` | 47.53×32.7×5.64 | OK | PASS | EXCLUDED_REAL_MATERIALS_RM2: Rigid printed belt deleted (W26/R2); use real Ø55x3mm black rubber O-ring or salvaged rubber belt |
| `cad/ribcage/stl/actuator_bar.stl` | 23.25×94.5×6.2 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/endstop_bumper.stl` | 9.0×9.0×9.95 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/heart_proxy_fitcheck.stl` | 104.0×130.0×40.0 | OK | PASS | EXCLUDED_OPTIONAL_FITCHECK: Optional 283cm3 dry-fit proxy (RIBCAGE.md §3) — omit from default schedule now that W8b heart mould is available |
| `cad/ribcage/stl/pivot_clevis.stl` | 16.0×16.4×11.0 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/reduction_rocker.stl` | 14.75×53.8×9.0 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/rib_01_upper.stl` | 88.3×63.52×10.0 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/rib_02_main_clamp.stl` | 103.5×72.2×10.5 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/rib_03_mid.stl` | 98.4×69.46×10.0 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/rib_04_bent_misfit.stl` | 86.25×69.9×10.0 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/rib_R4_largest_clamp.stl` | 122.9×38.0×11.0 | OK | PASS | EXCLUDED_REAL_MATERIALS_RM1: Printed rib arms replaced (W26/R2) by cold-bent 6.3mm mild steel rod on W15 pivots (retain PETG saddle collar on R4 for clamp_shoe_TPU) |
| `cad/ribcage/stl/rib_R5.stl` | 122.62×36.73×7.0 | OK | PASS | EXCLUDED_REAL_MATERIALS_RM1: Printed rib arms replaced (W26/R2) by cold-bent 6.3mm mild steel rod on W15 pivots (retain PETG saddle collar on R4 for clamp_shoe_TPU) |
| `cad/ribcage/stl/rib_R6.stl` | 120.96×34.96×7.0 | OK | PASS | EXCLUDED_REAL_MATERIALS_RM1: Printed rib arms replaced (W26/R2) by cold-bent 6.3mm mild steel rod on W15 pivots (retain PETG saddle collar on R4 for clamp_shoe_TPU) |
| `cad/ribcage/stl/rib_R7_bent_misfit.stl` | 117.47×33.96×7.0 | OK | PASS | EXCLUDED_REAL_MATERIALS_RM1: Printed rib arms replaced (W26/R2) by cold-bent 6.3mm mild steel rod on W15 pivots (retain PETG saddle collar on R4 for clamp_shoe_TPU) |
| `cad/ribcage/stl/ribcage_backplate.stl` | 144.0×156.0×10.0 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/servo_dual_cam.stl` | 26.31×27.43×9.0 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/servo_mount_rear.stl` | 82.0×92.0×21.5 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/spring_compliance_stage.stl` | 42.0×25.25×6.0 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/takeover_clamp_arm.stl` | 40.6×14.95×7.0 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/ribcage/stl/takeover_clamp_pad.stl` | 24.2×13.1×14.0 | OK | PASS | EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod) |
| `cad/structure/02_layer_plates/plate1_r1_c0.stl` | 148.33×146.5×13.5 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate1_r1_c1.stl` | 148.33×146.5×13.5 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate1_r1_c3.stl` | 148.33×146.5×13.5 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate1_r1_c5.stl` | 148.33×146.5×13.5 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate1_r2_c0.stl` | 148.33×146.5×13.5 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate1_r2_c3.stl` | 148.33×146.5×13.5 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate1_r2_c5.stl` | 148.33×146.5×13.5 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r0_c1.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r0_c2.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r0_c3.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r0_c4.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r1_c0.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r1_c1.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r1_c2.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r1_c3.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r1_c4.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r1_c5.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r2_c0.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r2_c1.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r2_c2.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r2_c3.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r2_c4.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r2_c5.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r3_c0.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r3_c1.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r3_c2.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r3_c4.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/02_layer_plates/plate2_r3_c5.stl` | 148.33×146.5×10.0 | OK | PASS | EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g) |
| `cad/structure/03_rear_cavity/electronics_tray.stl` | 169.0×110.0×16.0 | OK | PASS | EXCLUDED_DUPLICATE: Byte-for-byte duplicate of electronics_tray_logic.stl (W24 split into electronics_tray_logic + electronics_tray_power) |
| `cad/structure/03_rear_cavity/motor_bracket_25mm.stl` | 68.0×44.0×27.5 | OK | PASS | INTEGRATION_NOTE: Verify against 37mm Altronics J0064 lung motor (W4) vs 25mm JGA25-370 |
| `cad/structure/03_rear_cavity/motor_bracket_n20.stl` | 38.0×22.0×16.0 | OK | PASS | INTEGRATION_NOTE: Matches W1/Orchestrator GA12-N20 resolution for continuous gear sub-trains |
| `cad/structure/04_wall_mounting/french_cleat_board.stl` | 7.5×44.0×175.0 | OK | PASS | SAFETY_DO_NOT_USE_FOR_WALL_LOAD: Printed PLA/PETG cleats creep under 12kg in Brisbane heat; use Bunnings Hangman 45kg aluminium cleat (DECISIONS/W4) |
| `cad/structure/04_wall_mounting/french_cleat_wall.stl` | 7.5×44.0×175.0 | OK | PASS | SAFETY_DO_NOT_USE_FOR_WALL_LOAD: Printed PLA/PETG cleats creep under 12kg in Brisbane heat; use Bunnings Hangman 45kg aluminium cleat (DECISIONS/W4) |

## Complete STL Catalogue

| File | Branch | Plate | Dims (X×Y×Z mm) | Fit | WT | Material | Settings (LH/W/Inf) | Supports |
|---|---|---|---|---|---|---|---|---|
| `cad/eyes/stl/dominant_eyelid_lower.stl` | `local/main` | plate_41 | 36.5×17.6×23.88 | OK | PASS | PLA+ | 0.12mm / 3w / 15% | Tree (auto, build plate only) |
| `cad/eyes/stl/dominant_eyelid_upper.stl` | `local/main` | plate_42 | 32.9×16.9×23.88 | OK | PASS | PLA+ | 0.12mm / 3w / 15% | Tree (auto, build plate only) |
| `cad/eyes/stl/dominant_housing.stl` | `local/main` | plate_41 | 60.0×60.0×36.0 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/dominant_pan_yoke.stl` | `local/main` | plate_41 | 30.4×34.8×19.9 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/dominant_rear_plate.stl` | `local/main` | plate_41 | 60.0×60.0×17.5 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | None |
| `cad/eyes/stl/eyeball_24mm_gimbal.stl` | `local/main` | plate_41 | 23.91×25.69×20.17 | OK | PASS | PLA+ | 0.12mm / 3w / 15% | Tree (auto, build plate only) |
| `cad/eyes/stl/eyeball_24mm_hidden.stl` | `local/main` | plate_42 | 23.98×23.98×22.17 | OK | PASS | PLA+ | 0.12mm / 3w / 15% | None |
| `cad/eyes/stl/eyeball_24mm_trapped.stl` | `local/main` | plate_41 | 24.69×23.91×20.17 | OK | PASS | PLA+ | 0.12mm / 3w / 15% | None |
| `cad/eyes/stl/hidden_housing.stl` | `local/main` | plate_42 | 60.0×56.0×35.5 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/hidden_rear_plate.stl` | `local/main` | plate_42 | 60.0×56.0×19.5 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | None |
| `cad/eyes/stl/hidden_swing_arm.stl` | `local/main` | plate_41 | 30.2×24.4×11.0 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/rev4_gear_cap.stl` | `local/main` | plate_42 | 12.5×12.5×2.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/eyes/stl/rev4_gear_mount.stl` | `local/main` | plate_43 | 14.0×33.0×10.6 | OK | PASS | PETG | 0.16mm / 4w / 20% | None |
| `cad/eyes/stl/rev4_occluding_gear.stl` | `local/main` | plate_41 | 69.61×71.9×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/eyes/stl/servo_horn_eyelid_dual.stl` | `local/main` | plate_42 | 15.9×7.4×2.4 | OK | PASS | PLA+ | 0.12mm / 4w / 35% | None |
| `cad/eyes/stl/servo_horn_single_10mm.stl` | `local/main` | plate_42 | 15.8×7.2×2.2 | OK | PASS | PLA+ | 0.12mm / 4w / 35% | None |
| `cad/eyes/stl/simple_housing.stl` | `local/main` | plate_41 | 58.0×58.0×36.0 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/simple_rear_plate.stl` | `local/main` | plate_42 | 58.0×58.0×17.5 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | None |
| `cad/eyes/stl/trapped_housing.stl` | `local/main` | plate_42 | 44.0×52.0×35.0 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/trapped_rear_plate.stl` | `local/main` | plate_41 | 44.0×54.0×17.5 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | None |
| `cad/gears/stl/anchor_rev4_occluder_5t_z24.stl` | `local/main` | plate_30 | 79.13×83.2×7.95 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/anchor_trapped_eye_m2.0_z32_p.stl` | `local/main` | plate_30 | 68.0×68.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z14_n_t5_b4.2.stl` | `local/main` | plate_35 | 32.0×31.76×5.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z14_p_t5_b4.2.stl` | `local/main` | plate_35 | 32.0×31.76×5.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z16_n_t7_b4.2.stl` | `local/main` | plate_34 | 36.0×36.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z16_p_t7_b4.2.stl` | `local/main` | plate_34 | 36.0×36.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z18_n_t5_b4.2.stl` | `local/main` | plate_34 | 40.0×39.83×5.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z18_n_t7_b4.2.stl` | `local/main` | plate_33 | 40.0×39.9×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z18_p_t5_b4.2.stl` | `local/main` | plate_34 | 40.0×39.83×5.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z18_p_t7_b4.2.stl` | `local/main` | plate_34 | 40.0×39.9×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z20_n_t7_b4.2.stl` | `local/main` | plate_33 | 44.0×44.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z20_p_t7_b4.2.stl` | `local/main` | plate_33 | 44.0×44.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z22_n_t7_b4.2.stl` | `local/main` | plate_32 | 48.0×47.92×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z22_p_t7_b4.2.stl` | `local/main` | plate_32 | 48.0×47.92×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z24_n_t7_b4.2.stl` | `local/main` | plate_32 | 52.0×52.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z24_p_t7_b4.2.stl` | `local/main` | plate_32 | 52.0×52.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.0_z26_p_t7_b4.2.stl` | `local/main` | plate_31 | 56.0×55.94×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.5_z16_n_t7_b4.2.stl` | `local/main` | plate_31 | 45.0×45.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.5_z16_p_t7_b4.2.stl` | `local/main` | plate_32 | 45.0×45.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.5_z20_n_t7_b4.2.stl` | `local/main` | plate_31 | 55.0×55.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.5_z22_p_t7_b4.2.stl` | `local/main` | plate_31 | 60.0×59.86×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_hb_m2.5_z32_p_t7_b5.2.stl` | `local/main` | plate_30 | 85.0×85.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/gear_jammed_broken_m2.0_z22.stl` | `local/main` | plate_32 | 48.0×47.68×7.0 | OK | PASS | PLA+ | 0.2mm / 2w / 10% | None |
| `cad/gears/stl/gear_jammed_broken_m2.0_z24.stl` | `local/main` | plate_31 | 52.0×48.84×7.0 | OK | PASS | PLA+ | 0.2mm / 2w / 10% | None |
| `cad/gears/stl/gear_jammed_broken_m2.0_z26.stl` | `local/main` | plate_31 | 56.0×55.74×7.0 | OK | PASS | PLA+ | 0.2mm / 2w / 10% | None |
| `cad/gears/stl/gear_spur_m2.0_z14_0_t7_b4.2.stl` | `local/main` | plate_35 | 32.0×31.44×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_cam_follower_arm.stl` | `local/main` | plate_36 | 55.2×14.5×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_cam_lobe_2l.stl` | `local/main` | plate_35 | 28.69×30.77×9.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_chain_link_8mm.stl` | `local/main` | *(skip)* | 12.68×8.6×5.2 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_counter_frame.stl` | `local/main` | plate_30 | 48.0×26.0×20.5 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_counter_pawl.stl` | `local/main` | plate_37 | 36.0×9.7×6.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_counter_wheel_10t.stl` | `local/main` | plate_37 | 20.4×19.4×7.4 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_escape_wheel_15t.stl` | `local/main` | plate_33 | 43.83×43.76×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_escapement_anchor.stl` | `local/main` | plate_33 | 38.81×47.16×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_flywheel_r31.stl` | `local/main` | plate_30 | 62.0×62.0×9.5 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_needle_valve_body.stl` | `local/main` | plate_36 | 36.0×16.0×22.5 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_needle_valve_stem.stl` | `local/main` | plate_37 | 22.0×18.8×22.9 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_sprocket_12t_p8.stl` | `local/main` | *(skip)* | 33.63×33.63×6.5 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_voice_pulley_18t_htd3m.stl` | `local/main` | plate_36 | 22.19×22.19×9.7 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/mech_worm_bracket.stl` | `local/main` | plate_39 | 45.2×26.0×18.5 | OK | PASS | PETG | 0.12mm / 4w / 30% | None |
| `cad/gears/stl/mech_worm_screw_m2.stl` | `local/main` | plate_37 | 17.6×17.6×34.0 | OK | PASS | PLA+ | 0.12mm / 4w / 30% | None |
| `cad/gears/stl/mech_worm_wheel_m2.0_z20.stl` | `local/main` | plate_33 | 44.0×44.0×7.0 | OK | PASS | PLA+ | 0.12mm / 4w / 30% | None |
| `cad/gears/stl/pinion_28BYJ_clamp_m2.0_z12_n.stl` | `local/main` | plate_39 | 28.0×28.0×14.5 | OK | PASS | PETG | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/pinion_28BYJ_m2.0_z12_n_t7.stl` | `local/main` | plate_36 | 28.0×28.0×14.5 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/pinion_28BYJ_m2.0_z14_n_t7.stl` | `local/main` | plate_35 | 32.0×31.85×14.5 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/pinion_28BYJ_m2.5_z12_n_t7.stl` | `local/main` | plate_34 | 35.0×35.0×14.5 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/slip_clutch_flange_6mmD.stl` | `local/main` | plate_35 | 32.0×32.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/slip_clutch_flange_m4.stl` | `local/main` | plate_36 | 26.0×26.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/slip_clutch_spring_cap_m4.stl` | `local/main` | plate_36 | 25.8×24.0×6.5 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/slip_clutch_tpu_pad_24mm.stl` | `local/main` | plate_40 | 24.0×24.0×2.0 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/gears/stl/spacer_p0_h1.5mm_m4.stl` | `local/main` | plate_37 | 12.0×12.0×1.6 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/spacer_p1_h14.5mm_m4.stl` | `local/main` | plate_37 | 12.0×12.0×14.5 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/gears/stl/spacer_p2_h26.5mm_m4.stl` | `local/main` | plate_38 | 12.0×12.0×26.5 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `cad/hydraulics/stl/01_clamp_dual_base.stl` | `local/main` | plate_73 | 22.0×80.0×13.7 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/01_clamp_dual_cap.stl` | `local/main` | plate_74 | 22.0×58.0×13.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/01_clamp_gasket_tpu.stl` | `local/main` | plate_76 | 16.45×16.6×21.4 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/01_clamp_single_base.stl` | `local/main` | plate_74 | 22.0×52.0×13.7 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/01_clamp_single_cap.stl` | `local/main` | plate_75 | 22.0×32.0×13.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/01_clamp_thumbscrew_m3.stl` | `local/main` | *(skip)* | 14.74×14.8×10.8 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/02_junction_cross.stl` | `local/main` | plate_72 | 52.0×75.8×26.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/hydraulics/stl/02_junction_end_barb.stl` | `local/main` | plate_74 | 51.9×44.0×26.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/02_junction_gland_collar.stl` | `local/main` | plate_75 | 22.0×30.0×8.6 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/02_junction_tee_detour.stl` | `local/main` | plate_73 | 62.0×59.9×26.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/hydraulics/stl/02_junction_tee_straight.stl` | `local/main` | plate_74 | 52.0×59.9×26.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/hydraulics/stl/02_junction_tpu_seal.stl` | `local/main` | plate_76 | 15.65×15.65×5.0 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/03_valve_body.stl` | `local/main` | plate_73 | 78.8×44.0×17.55 | OK | PASS | PETG | 0.16mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/hydraulics/stl/03_valve_bonnet.stl` | `local/main` | plate_74 | 30.0×30.0×18.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/03_valve_diaphragm_tpu.stl` | `local/main` | plate_76 | 30.0×30.0×2.6 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/03_valve_handwheel.stl` | `local/main` | plate_74 | 43.4×43.4×7.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/03_valve_stem.stl` | `local/main` | plate_73 | 11.2×11.2×26.3 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/04_bulkhead_body.stl` | `local/main` | plate_75 | 25.4×22.0×66.8 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/04_bulkhead_gasket_tpu.stl` | `local/main` | plate_76 | 22.0×22.0×1.8 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/04_bulkhead_nut.stl` | `local/main` | plate_75 | 25.4×22.0×7.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/04_pump_clamp_bar.stl` | `local/main` | plate_71 | 16.0×58.0×7.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/04_pump_cradle.stl` | `local/main` | plate_71 | 124.0×84.0×22.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/04_pump_grommet_tpu.stl` | `local/main` | plate_76 | 19.0×19.0×12.3 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/05_drain_body.stl` | `local/main` | plate_73 | 71.8×36.0×27.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/05_drain_cap.stl` | `local/main` | plate_75 | 27.07×21.73×15.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/05_drain_gasket_tpu.stl` | `local/main` | plate_76 | 11.6×11.6×2.0 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/05_fill_bleed_body.stl` | `local/main` | plate_73 | 71.8×38.0×27.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/05_fill_bleed_cap.stl` | `local/main` | plate_75 | 23.74×23.8×13.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/05_fill_bleed_gasket_tpu.stl` | `local/main` | plate_76 | 13.6×13.6×2.0 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/05_reservoir_body.stl` | `local/main` | plate_72 | 117.8×64.0×22.6 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/05_reservoir_gasket_tpu.stl` | `local/main` | plate_76 | 76.0×54.0×2.0 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/05_reservoir_lid.stl` | `local/main` | plate_72 | 76.0×54.0×4.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/06_drip_gutter_endcap.stl` | `local/main` | plate_75 | 16.5×36.0×22.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/06_drip_gutter_segment.stl` | `local/main` | plate_72 | 162.0×42.5×32.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/06_drip_sponge_carrier.stl` | `local/main` | plate_71 | 75.0×39.0×24.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/06_drip_sump_window.stl` | `local/main` | plate_73 | 92.0×73.4×54.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/06_pump_drip_tray.stl` | `local/main` | plate_71 | 145.9×74.0×27.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/07_pulse_bulb_tpu.stl` | `local/main` | plate_77 | 26.0×26.0×16.7 | OK | PASS | TPU 95A | 0.16mm / 2w / 0% | None |
| `cad/hydraulics/stl/07_pulse_clamp_ring_petg.stl` | `local/main` | plate_74 | 28.0×28.0×4.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/07_pulse_housing_petg.stl` | `local/main` | plate_74 | 68.8×46.0×12.55 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/07_pulse_mold_core_petg.stl` | `local/main` | plate_74 | 39.0×39.0×21.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/07_pulse_mold_outer_petg.stl` | `local/main` | plate_74 | 39.0×39.0×21.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/07_return_bend_guide_petg.stl` | `local/main` | plate_72 | 39.2×58.4×10.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/flesh/F1_web_master.stl` | `local/main` | *(skip)* | 97.5×69.0×9.1 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/flesh/F1_web_press_mould_lower.stl` | `local/main` | plate_54 | 125.7×97.2×13.5 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/flesh/F1_web_press_mould_upper.stl` | `local/main` | plate_55 | 125.7×97.2×14.1 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/flesh/F2_gearcap_master.stl` | `local/main` | *(skip)* | 89.7×81.6×11.36 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/flesh/F2_gearcap_press_mould_lower.stl` | `local/main` | plate_52 | 117.9×109.8×13.51 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/flesh/F2_gearcap_press_mould_upper.stl` | `local/main` | plate_53 | 117.9×109.8×16.38 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/flesh/F3_fatpad_master.stl` | `local/main` | *(skip)* | 75.6×59.7×8.25 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/flesh/F3_fatpad_press_mould_lower.stl` | `local/main` | plate_58 | 103.8×87.9×10.5 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/flesh/F3_fatpad_press_mould_upper.stl` | `local/main` | plate_59 | 103.8×87.9×13.26 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/flesh/F4_drape_master.stl` | `local/main` | *(skip)* | 75.6×78.6×9.13 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/flesh/F4_drape_press_mould_lower.stl` | `local/main` | plate_56 | 103.8×106.8×12.55 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/flesh/F4_drape_press_mould_upper.stl` | `local/main` | plate_57 | 103.8×106.8×13.4 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/heart/heart_master_hollow_6mm.stl` | `local/main` | *(skip)* | 94.4×140.0×40.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/heart/heart_master_solid.stl` | `local/main` | *(skip)* | 94.4×140.0×40.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/lungs/lung_L_small_backing_plate.stl` | `local/main` | plate_63 | 94.8×130.4×23.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/lungs/lung_L_small_clamp_collar.stl` | `local/main` | plate_64 | 83.2×132.4×8.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/lungs/lung_L_small_master_hollow_2p5mm.stl` | `local/main` | *(skip)* | 81.6×130.8×26.03 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/lungs/lung_L_small_master_hollow_3p0mm.stl` | `local/main` | *(skip)* | 81.6×130.8×26.03 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/lungs/lung_L_small_master_solid.stl` | `local/main` | *(skip)* | 81.6×130.8×26.03 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/lungs/lung_R_big_backing_plate.stl` | `local/main` | plate_60 | 116.8×170.8×23.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/lungs/lung_R_big_clamp_collar.stl` | `local/main` | plate_61 | 105.2×172.8×8.0 | TIGHT_FIT | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/lungs/lung_R_big_master_hollow_2p5mm.stl` | `local/main` | *(skip)* | 103.6×171.2×30.02 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/lungs/lung_R_big_master_hollow_3p0mm.stl` | `local/main` | *(skip)* | 103.6×171.2×30.02 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/lungs/lung_R_big_master_solid.stl` | `local/main` | *(skip)* | 103.6×171.2×30.02 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/organs/stl/moulds_heart/heart_mould_block.stl` | `local/main` | plate_44 | 125.6×171.2×44.0 | OK | PASS | PLA+ | 0.16mm / 3w / 10% | None |
| `cad/organs/stl/moulds_heart/heart_mould_lid_core_6mm.stl` | `local/main` | plate_45 | 125.6×171.2×38.61 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/moulds_heart/heart_mould_lid_solid.stl` | `local/main` | *(skip)* | 125.6×171.2×11.0 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_L_small/lung_L_small_mould_block.stl` | `local/main` | plate_46 | 112.8×162.0×30.04 | OK | PASS | PLA+ | 0.16mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_L_small/lung_L_small_mould_lid_core2p5.stl` | `local/main` | plate_47 | 112.8×162.0×29.53 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_L_small/lung_L_small_mould_lid_core3p0.stl` | `local/main` | *(skip)* | 112.8×162.0×29.03 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_L_small/lung_L_small_mould_lid_solid.stl` | `local/main` | *(skip)* | 112.8×162.0×11.0 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_block_A_top.stl` | `local/main` | plate_48 | 162.8×101.2×34.02 | OK | PASS | PLA+ | 0.16mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_block_B_bottom.stl` | `local/main` | plate_49 | 162.8×101.2×34.02 | OK | PASS | PLA+ | 0.16mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_dowel_pins_x2.stl` | `local/main` | plate_44 | 19.0×12.8×4.4 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_lid_core2p5_A_top.stl` | `local/main` | plate_50 | 134.8×101.21×29.03 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_lid_core2p5_B_bottom.stl` | `local/main` | plate_51 | 134.8×101.2×33.52 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_lid_core3p0_A_top.stl` | `local/main` | *(skip)* | 134.8×101.2×28.42 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_lid_core3p0_B_bottom.stl` | `local/main` | *(skip)* | 134.8×101.2×33.02 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_lid_solid_A_top.stl` | `local/main` | *(skip)* | 134.8×101.2×11.0 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/organs/stl/moulds_lung_R_big/lung_R_big_mould_lid_solid_B_bottom.stl` | `local/main` | *(skip)* | 134.8×101.2×11.0 | OK | PASS | PLA+ | 0.2mm / 3w / 10% | None |
| `cad/pneumatics/stl/assemblies/ASM_lung_drive_complete.stl` | `local/main` | *(skip)* | 273.03×252.73×31.0 | OVERSIZE_REDESIGN | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/assemblies/ASM_throat_voice_complete.stl` | `local/main` | *(skip)* | 84.0×72.15×32.1 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A01_lung_bellows_tpu.stl` | `local/main` | plate_70 | 152.0×30.0×108.0 | OK | PASS | TPU 95A | 0.16mm / 3w / 100% | None |
| `cad/pneumatics/stl/lung_drive/A02_bellows_base_frame_petg.stl` | `local/main` | plate_66 | 174.0×163.0×28.0 | TIGHT_FIT | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A03_bellows_moving_platen_petg.stl` | `local/main` | plate_67 | 174.0×27.0×28.0 | TIGHT_FIT | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A04_crank_drive_gear_m2_30t_petg.stl` | `local/main` | plate_68 | 63.8×63.78×20.0 | OK | PASS | PETG | 0.16mm / 4w / 20% | None |
| `cad/pneumatics/stl/lung_drive/A05_motor_pinion_m2_15t_petg.stl` | `local/main` | plate_69 | 33.78×33.76×18.0 | OK | PASS | PETG | 0.16mm / 4w / 20% | None |
| `cad/pneumatics/stl/lung_drive/A06_walking_beam_rocker_petg.stl` | `local/main` | plate_69 | 138.0×22.0×14.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A07_conrod_and_pushrod_petg.stl` | `local/main` | plate_69 | 82.0×31.5×6.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A08_airway_y_manifold_petg.stl` | `local/main` | plate_68 | 67.04×62.73×26.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/pneumatics/stl/lung_drive/A09_leak_valve_needle_knob_petg.stl` | `local/main` | plate_68 | 38.3×17.8×24.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A10_bellows_clamp_ring_petg.stl` | `local/main` | plate_68 | 152.0×30.0×4.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/throat_voice/B01_voice_chassis_base_petg.stl` | `local/main` | *(skip)* | 78.0×58.0×15.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/pneumatics/stl/throat_voice/B02_voice_mini_bellows_tpu.stl` | `local/main` | plate_70 | 30.0×20.0×34.0 | OK | PASS | TPU 95A | 0.16mm / 3w / 100% | None |
| `cad/pneumatics/stl/throat_voice/B03_voice_reed_box_petg.stl` | `local/main` | plate_69 | 51.0×42.5×25.6 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/throat_voice/B04_voice_pulleys_and_linkage_petg.stl` | `local/main` | plate_68 | 67.5×55.0×13.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/throat_voice/B05_voice_slipped_belt_tpu.stl` | `local/main` | *(skip)* | 47.53×32.7×5.64 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/pneumatics/stl/throat_voice/B06_throat_strain_collar_petg.stl` | `local/main` | plate_68 | 54.0×70.4×42.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/throat_voice/B07_throat_servo_cam_mount_petg.stl` | `local/main` | plate_69 | 76.5×47.0×14.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/throat_voice/B08_alt_scalloped_handwheel_for_W11_petg.stl` | `local/main` | plate_69 | 33.0×32.91×7.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/actuator_bar.stl` | `local/main` | *(skip)* | 23.25×94.5×6.2 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/bottom_tie.stl` | `local/main` | plate_62 | 106.0×10.0×8.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/cam_stack.stl` | `local/main` | plate_63 | 23.0×23.0×22.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/clamp_shoe_TPU.stl` | `local/main` | plate_65 | 12.0×12.0×3.3 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/ribcage/stl/comb_R5_R7.stl` | `local/main` | plate_60 | 76.5×38.0×11.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/drive_cover.stl` | `local/main` | plate_48 | 62.0×82.0×42.96 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/endstop_bumper.stl` | `local/main` | *(skip)* | 9.0×9.0×9.95 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/ribcage/stl/heart_proxy_fitcheck.stl` | `local/main` | *(skip)* | 104.0×130.0×40.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/pivot_clevis.stl` | `local/main` | *(skip)* | 16.0×16.4×11.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/reduction_rocker.stl` | `local/main` | *(skip)* | 14.75×53.8×9.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/rib_01_upper.stl` | `local/main` | *(skip)* | 88.3×63.52×10.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/rib_02_main_clamp.stl` | `local/main` | *(skip)* | 103.5×72.2×10.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/rib_03_mid.stl` | `local/main` | *(skip)* | 98.4×69.46×10.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/rib_04_bent_misfit.stl` | `local/main` | *(skip)* | 86.25×69.9×10.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/rib_R4_largest_clamp.stl` | `local/main` | *(skip)* | 122.9×38.0×11.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/rib_R5.stl` | `local/main` | *(skip)* | 122.62×36.73×7.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/rib_R6.stl` | `local/main` | *(skip)* | 120.96×34.96×7.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/rib_R7_bent_misfit.stl` | `local/main` | *(skip)* | 117.47×33.96×7.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/ribcage_backplate.stl` | `local/main` | *(skip)* | 144.0×156.0×10.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/rocker_B.stl` | `local/main` | plate_63 | 76.5×12.0×11.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/servo_dual_cam.stl` | `local/main` | *(skip)* | 26.31×27.43×9.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/servo_mount.stl` | `local/main` | plate_62 | 45.0×35.55×15.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/servo_mount_rear.stl` | `local/main` | *(skip)* | 82.0×92.0×21.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/spine_plate.stl` | `local/main` | plate_62 | 104.0×146.0×19.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/spring_compliance_stage.stl` | `local/main` | *(skip)* | 42.0×25.25×6.0 | OK | PASS | PLA+ | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/spring_preload_shims.stl` | `local/main` | plate_62 | 92.4×22.4×2.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/sternum_rail.stl` | `local/main` | plate_62 | 12.0×92.0×12.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/takeover_clamp_arm.stl` | `local/main` | *(skip)* | 40.6×14.95×7.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/takeover_clamp_pad.stl` | `local/main` | *(skip)* | 24.2×13.1×14.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/ribcage/stl/test_coupon_tolerances.stl` | `local/main` | plate_60 | 64.0×34.0×12.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/01_frame_extension/frame_corner.stl` | `local/main` | plate_03 | 92.0×82.0×75.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/01_frame_extension/frame_horiz.stl` | `local/main` | plate_03 | 160.0×18.0×75.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/01_frame_extension/frame_horiz_cable.stl` | `local/main` | plate_03 | 160.0×18.0×75.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/01_frame_extension/frame_horiz_vent.stl` | `local/main` | plate_03 | 160.0×18.0×75.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/01_frame_extension/frame_retainer.stl` | `local/main` | plate_03 | 22.0×28.0×8.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/01_frame_extension/frame_vert.stl` | `local/main` | plate_04 | 158.67×18.0×75.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/02_layer_plates/bearing_carrier_608zz_single.stl` | `local/main` | plate_28 | 46.0×28.0×9.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/bearing_carrier_608zz_twin_32mm.stl` | `local/main` | plate_28 | 78.0×28.0×9.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/bearing_carrier_m4_624zz_single.stl` | `local/main` | plate_07 | 34.0×20.0×7.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/bearing_carrier_motor_pinion_608zz.stl` | `local/main` | plate_28 | 44.0×44.0×10.0 | OK | PASS | PETG | 0.16mm / 4w / 20% | None |
| `cad/structure/02_layer_plates/main_board_drill_jig.stl` | `local/main` | plate_05 | 154.0×154.0×14.0 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `cad/structure/02_layer_plates/plate1_r0_c0.stl` | `local/main` | plate_06 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r0_c1.stl` | `local/main` | plate_07 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r0_c2.stl` | `local/main` | plate_08 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r0_c3.stl` | `local/main` | plate_09 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r0_c4.stl` | `local/main` | plate_10 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r0_c5.stl` | `local/main` | plate_11 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r1_c0.stl` | `local/main` | *(skip)* | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r1_c1.stl` | `local/main` | *(skip)* | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r1_c2.stl` | `local/main` | plate_12 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r1_c3.stl` | `local/main` | *(skip)* | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r1_c4.stl` | `local/main` | plate_13 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r1_c5.stl` | `local/main` | *(skip)* | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r2_c0.stl` | `local/main` | *(skip)* | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r2_c1.stl` | `local/main` | plate_14 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r2_c2.stl` | `local/main` | plate_15 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r2_c3.stl` | `local/main` | *(skip)* | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r2_c4.stl` | `local/main` | plate_16 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r2_c5.stl` | `local/main` | *(skip)* | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r3_c0.stl` | `local/main` | plate_17 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r3_c1.stl` | `local/main` | plate_18 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r3_c2.stl` | `local/main` | plate_19 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r3_c3.stl` | `local/main` | plate_20 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r3_c4.stl` | `local/main` | plate_21 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate1_r3_c5.stl` | `local/main` | plate_22 | 148.33×146.5×13.5 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r0_c0.stl` | `local/main` | plate_23 | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r0_c1.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r0_c2.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r0_c3.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r0_c4.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r0_c5.stl` | `local/main` | plate_24 | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r1_c0.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r1_c1.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r1_c2.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r1_c3.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r1_c4.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r1_c5.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r2_c0.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r2_c1.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r2_c2.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r2_c3.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r2_c4.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r2_c5.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r3_c0.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r3_c1.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r3_c2.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r3_c3.stl` | `local/main` | plate_25 | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r3_c4.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate2_r3_c5.stl` | `local/main` | *(skip)* | 148.33×146.5×10.0 | OK | PASS | PETG | 0.2mm / 3w / 10% | None |
| `cad/structure/02_layer_plates/plate_splice_key.stl` | `local/main` | plate_06 | 34.0×16.0×3.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/plate_standoff_spacer_pack.stl` | `local/main` | plate_28 | 84.0×29.0×11.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/standoff_30mm_cavity.stl` | `local/main` | plate_07 | 18.0×18.0×30.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/03_rear_cavity/cable_raceway_140mm.stl` | `local/main` | plate_06 | 140.0×20.0×14.0 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `cad/structure/03_rear_cavity/electronics_tray.stl` | `local/main` | *(skip)* | 169.0×110.0×16.0 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `cad/structure/03_rear_cavity/electronics_tray_logic.stl` | `local/main` | plate_26 | 169.0×110.0×16.0 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `cad/structure/03_rear_cavity/electronics_tray_power.stl` | `local/main` | plate_27 | 169.0×110.0×16.0 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `cad/structure/03_rear_cavity/motor_bracket_25mm.stl` | `local/main` | plate_26 | 68.0×44.0×27.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/03_rear_cavity/motor_bracket_28byj48.stl` | `local/main` | plate_28 | 54.0×42.0×6.95 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/03_rear_cavity/motor_bracket_37mm_horiz.stl` | `local/main` | plate_26 | 84.0×56.0×28.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/03_rear_cavity/motor_bracket_jgy370_rightangle.stl` | `local/main` | plate_27 | 86.0×52.0×15.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/03_rear_cavity/motor_bracket_n20.stl` | `local/main` | plate_27 | 38.0×22.0×16.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/04_wall_mounting/french_cleat_board.stl` | `local/main` | *(skip)* | 7.5×44.0×175.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/04_wall_mounting/french_cleat_wall.stl` | `local/main` | *(skip)* | 7.5×44.0×175.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/04_wall_mounting/safety_tether_anchor.stl` | `local/main` | plate_28 | 34.0×24.0×7.65 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/04_wall_mounting/wall_spacer_pad.stl` | `local/main` | plate_29 | 32.0×32.0×7.5 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/structure/05_frame_adapter/frame_adapter_clip_corner.stl` | `local/main` | plate_27 | 49.8×49.8×14.95 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/05_frame_adapter/frame_adapter_clip_straight.stl` | `local/main` | plate_06 | 16.0×26.0×14.95 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/05_frame_adapter/frame_service_foot.stl` | `local/main` | plate_28 | 48.0×48.0×32.0 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `cad/structure/05_frame_adapter/frame_spacer_shim_pack.stl` | `local/main` | plate_28 | 90.0×22.0×3.0 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `print/fit_test_kit/fit_test_gear_carrier.stl` | `local/main` | plate_02 | 145.5×84.0×15.4 | OK | PASS | PETG | 0.16mm / 4w / 20% | None |
| `print/fit_test_kit/fit_test_gears_m150.stl` | `local/main` | plate_01 | 69.57×36.09×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `print/fit_test_kit/fit_test_gears_m175.stl` | `local/main` | plate_01 | 80.5×42.11×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `print/fit_test_kit/fit_test_gears_m200.stl` | `local/main` | plate_01 | 82.68×43.72×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 20% | None |
| `print/fit_test_kit/fit_test_inserts_holes.stl` | `local/main` | plate_02 | 136.0×48.0×10.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `print/fit_test_kit/fit_test_pipe_clamps.stl` | `local/main` | plate_02 | 166.0×23.2×12.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `print/fit_test_kit/fit_test_servo_pockets.stl` | `local/main` | plate_01 | 122.0×66.0×12.0 | OK | PASS | PLA+ | 0.16mm / 4w / 25% | None |
