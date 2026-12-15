# Master Print Inventory — HUMAN ON DISPLAY (Bambu Lab A1 Mini)

- **Total STLs catalogued:** 159
- **Plate-eligible printable parts:** 154
- **Watertight / Manifold:** 159 / 159
- **Oversize (>180 mm cube, needs split/redesign):** 1
- **Flagged parts (safety, integration, reference, or fit notes):** 17

## Flagged Parts Requiring Attention

| File | Dimensions (mm) | Bed Fit | Watertight | Flags |
|---|---|---|---|---|
| `cad/eyes/stl/eyeball_24mm_gimbal.stl` | 23.91×25.69×20.17 | OK | PASS | VERIFY_CABOCHON: Confirm 25mm glass cabochon dome (W3) fits 24mm eyeball socket |
| `cad/eyes/stl/eyeball_24mm_hidden.stl` | 23.98×23.98×22.17 | OK | PASS | VERIFY_CABOCHON: Confirm 25mm glass cabochon dome (W3) fits 24mm eyeball socket |
| `cad/eyes/stl/eyeball_24mm_trapped.stl` | 24.69×23.91×20.17 | OK | PASS | VERIFY_CABOCHON: Confirm 25mm glass cabochon dome (W3) fits 24mm eyeball socket |
| `cad/hydraulics/stl/03_valve_body.stl` | 78.8×44.0×17.55 | OK | PASS | HYDRAULIC_SAFETY: Prop valve ONLY — never restrict live peristaltic series loop (W2) |
| `cad/hydraulics/stl/03_valve_bonnet.stl` | 30.0×30.0×18.0 | OK | PASS | HYDRAULIC_SAFETY: Prop valve ONLY — never restrict live peristaltic series loop (W2) |
| `cad/hydraulics/stl/03_valve_diaphragm_tpu.stl` | 30.0×30.0×2.6 | OK | PASS | HYDRAULIC_SAFETY: Prop valve ONLY — never restrict live peristaltic series loop (W2) |
| `cad/hydraulics/stl/03_valve_handwheel.stl` | 43.4×43.4×7.0 | OK | PASS | HYDRAULIC_SAFETY: Prop valve ONLY — never restrict live peristaltic series loop (W2) |
| `cad/hydraulics/stl/03_valve_stem.stl` | 11.2×11.2×26.3 | OK | PASS | HYDRAULIC_SAFETY: Prop valve ONLY — never restrict live peristaltic series loop (W2) |
| `cad/pneumatics/stl/assemblies/ASM_artery_valve_complete.stl` | 30.0×30.0×36.0 | OK | PASS | REF_ASSEMBLY_DO_NOT_PRINT |
| `cad/pneumatics/stl/assemblies/ASM_lung_drive_complete.stl` | 273.52×252.73×31.0 | OVERSIZE_REDESIGN | PASS | REF_ASSEMBLY_DO_NOT_PRINT; OVERSIZE_EXCEEDS_180MM_CUBE (273.5x252.7x31.0mm) — REDESIGN/SPLIT REQUIRED |
| `cad/pneumatics/stl/assemblies/ASM_throat_voice_complete.stl` | 84.0×72.15×32.1 | OK | PASS | REF_ASSEMBLY_DO_NOT_PRINT |
| `cad/pneumatics/stl/lung_drive/A02_bellows_base_frame_petg.stl` | 174.0×163.0×28.0 | TIGHT_FIT | PASS | TIGHT_FIT_NEAR_180MM_EDGE |
| `cad/pneumatics/stl/lung_drive/A03_bellows_moving_platen_petg.stl` | 174.0×27.0×28.0 | TIGHT_FIT | PASS | TIGHT_FIT_NEAR_180MM_EDGE |
| `cad/structure/03_rear_cavity/motor_bracket_25mm.stl` | 64.0×44.0×27.5 | OK | PASS | INTEGRATION_NOTE: Verify against 37mm Altronics J0064 lung motor (W4) vs 25mm JGA25-370 |
| `cad/structure/03_rear_cavity/motor_bracket_n20.stl` | 38.0×22.0×18.0 | OK | PASS | INTEGRATION_NOTE: Matches W1/Orchestrator GA12-N20 resolution for continuous gear sub-trains |
| `cad/structure/04_wall_mounting/french_cleat_piece_section.stl` | 158.0×10.0×48.0 | OK | PASS | SAFETY_DO_NOT_USE_FOR_WALL_LOAD: Printed PLA/PETG cleats creep under 12kg in Brisbane heat; use Bunnings Hangman 45kg aluminium cleat (DECISIONS/W4) |
| `cad/structure/04_wall_mounting/french_cleat_wall_section.stl` | 158.0×10.0×48.0 | OK | PASS | SAFETY_DO_NOT_USE_FOR_WALL_LOAD: Printed PLA/PETG cleats creep under 12kg in Brisbane heat; use Bunnings Hangman 45kg aluminium cleat (DECISIONS/W4) |

## Complete STL Catalogue

| File | Branch | Plate | Dims (X×Y×Z mm) | Fit | WT | Material | Settings (LH/W/Inf) | Supports |
|---|---|---|---|---|---|---|---|---|
| `cad/eyes/stl/dominant_eyelid_lower.stl` | `local/main` | plate_23 | 36.5×17.6×23.88 | OK | PASS | PLA+ | 0.12mm / 3w / 15% | Tree (auto, build plate only) |
| `cad/eyes/stl/dominant_eyelid_upper.stl` | `local/main` | plate_24 | 32.9×16.9×23.88 | OK | PASS | PLA+ | 0.12mm / 3w / 15% | Tree (auto, build plate only) |
| `cad/eyes/stl/dominant_housing.stl` | `local/main` | plate_23 | 60.0×60.0×36.0 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/dominant_pan_yoke.stl` | `local/main` | plate_23 | 30.4×34.8×19.9 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/dominant_rear_plate.stl` | `local/main` | plate_23 | 60.0×60.0×17.5 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | None |
| `cad/eyes/stl/eyeball_24mm_gimbal.stl` | `local/main` | plate_23 | 23.91×25.69×20.17 | OK | PASS | PLA+ | 0.12mm / 3w / 15% | Tree (auto, build plate only) |
| `cad/eyes/stl/eyeball_24mm_hidden.stl` | `local/main` | plate_24 | 23.98×23.98×22.17 | OK | PASS | PLA+ | 0.12mm / 3w / 15% | None |
| `cad/eyes/stl/eyeball_24mm_trapped.stl` | `local/main` | plate_23 | 24.69×23.91×20.17 | OK | PASS | PLA+ | 0.12mm / 3w / 15% | None |
| `cad/eyes/stl/hidden_housing.stl` | `local/main` | plate_24 | 60.0×56.0×35.5 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/hidden_rear_plate.stl` | `local/main` | plate_24 | 60.0×56.0×19.5 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | None |
| `cad/eyes/stl/hidden_swing_arm.stl` | `local/main` | plate_23 | 30.2×24.4×11.0 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/rev4_gear_cap.stl` | `local/main` | plate_24 | 12.5×12.5×2.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/eyes/stl/rev4_gear_mount.stl` | `local/main` | plate_25 | 14.0×33.0×10.6 | OK | PASS | PETG | 0.16mm / 4w / 35% | None |
| `cad/eyes/stl/rev4_occluding_gear.stl` | `local/main` | plate_23 | 69.61×71.9×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/eyes/stl/servo_horn_eyelid_dual.stl` | `local/main` | plate_24 | 15.9×7.4×2.4 | OK | PASS | PLA+ | 0.12mm / 4w / 35% | None |
| `cad/eyes/stl/servo_horn_single_10mm.stl` | `local/main` | plate_24 | 15.8×7.2×2.2 | OK | PASS | PLA+ | 0.12mm / 4w / 35% | None |
| `cad/eyes/stl/simple_housing.stl` | `local/main` | plate_23 | 58.0×58.0×36.0 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/simple_rear_plate.stl` | `local/main` | plate_24 | 58.0×58.0×17.5 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | None |
| `cad/eyes/stl/trapped_housing.stl` | `local/main` | plate_24 | 44.0×52.0×35.0 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | Tree (auto, build plate only) |
| `cad/eyes/stl/trapped_rear_plate.stl` | `local/main` | plate_23 | 44.0×54.0×17.5 | OK | PASS | PLA+ | 0.16mm / 3w / 20% | None |
| `cad/gears/stl/anchor_bellows_crank_m2.0_z30_p.stl` | `local/main` | plate_15 | 64.0×63.95×16.5 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/anchor_rev4_occluder_5t_z24.stl` | `local/main` | plate_14 | 79.13×83.2×7.95 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/anchor_trapped_eye_m2.0_z32_p.stl` | `local/main` | plate_14 | 68.0×68.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z14_n_t5_b4.2.stl` | `local/main` | plate_19 | 32.0×31.76×5.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z14_p_t5_b4.2.stl` | `local/main` | plate_19 | 32.0×31.76×5.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z16_n_t7_b4.2.stl` | `local/main` | plate_15 | 36.0×36.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z16_p_t7_b4.2.stl` | `local/main` | plate_18 | 36.0×36.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z18_n_t7_b4.2.stl` | `local/main` | plate_18 | 40.0×39.9×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z18_p_t5_b4.2.stl` | `local/main` | plate_18 | 40.0×39.83×5.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z18_p_t7_b4.2.stl` | `local/main` | plate_18 | 40.0×39.9×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z20_n_t7_b4.2.stl` | `local/main` | plate_17 | 44.0×44.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z20_p_t7_b4.2.stl` | `local/main` | plate_17 | 44.0×44.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z22_n_t7_b4.2.stl` | `local/main` | plate_16 | 48.0×47.92×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z22_p_t7_b4.2.stl` | `local/main` | plate_17 | 48.0×47.92×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z24_n_t7_b4.2.stl` | `local/main` | plate_16 | 52.0×52.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z26_p_t7_b4.2.stl` | `local/main` | plate_15 | 56.0×55.94×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.0_z28_n_t7_b4.2.stl` | `local/main` | plate_15 | 60.0×60.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.5_z16_p_t8_b4.2.stl` | `local/main` | plate_15 | 45.0×45.0×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.5_z20_n_t8_b4.2.stl` | `local/main` | plate_16 | 55.0×55.0×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.5_z24_p_t8_b4.2.stl` | `local/main` | plate_14 | 65.0×65.0×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_hb_m2.5_z32_p_t8_b5.2.stl` | `local/main` | plate_14 | 85.0×85.0×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_jammed_broken_m2.0_z22.stl` | `local/main` | plate_17 | 48.0×47.68×7.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/gears/stl/gear_jammed_broken_m2.0_z26.stl` | `local/main` | plate_16 | 56.0×55.74×7.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/gears/stl/gear_spur_m2.0_z14_0_t8_b4.2.stl` | `local/main` | plate_19 | 32.0×31.44×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_spur_m2.0_z22_0_t7_b4.2.stl` | `local/main` | plate_17 | 48.0×47.68×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_spur_m2.0_z24_0_t7_b4.2.stl` | `local/main` | plate_16 | 52.0×52.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_spur_m2.0_z26_0_t7_b4.2.stl` | `local/main` | plate_16 | 56.0×55.74×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/gear_spur_m2.0_z28_0_t7_b4.2.stl` | `local/main` | plate_15 | 60.0×60.0×7.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/mech_cam_follower_arm.stl` | `local/main` | plate_20 | 55.2×14.5×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/mech_cam_lobe_2l.stl` | `local/main` | plate_14 | 28.69×30.77×9.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/mech_chain_link_8mm.stl` | `local/main` | plate_14 | 12.68×8.6×5.2 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/mech_escape_wheel_15t.stl` | `local/main` | plate_18 | 43.83×43.76×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/mech_escapement_anchor.stl` | `local/main` | plate_18 | 38.81×47.16×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/mech_sprocket_12t_p8.stl` | `local/main` | plate_19 | 33.63×33.63×6.5 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/mech_voice_pulley_18t_htd3m.stl` | `local/main` | plate_20 | 22.19×22.19×9.7 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/mech_worm_bracket.stl` | `local/main` | plate_22 | 45.2×26.0×18.5 | OK | PASS | PETG | 0.12mm / 4w / 35% | None |
| `cad/gears/stl/mech_worm_screw_m2.stl` | `local/main` | plate_20 | 17.6×17.6×34.0 | OK | PASS | PLA+ | 0.12mm / 4w / 35% | None |
| `cad/gears/stl/mech_worm_wheel_m2.0_z20.stl` | `local/main` | plate_17 | 44.0×44.0×8.0 | OK | PASS | PLA+ | 0.12mm / 4w / 35% | None |
| `cad/gears/stl/pinion_JGA25_clamp_m2.0_z14_n.stl` | `local/main` | plate_22 | 32.0×31.85×15.0 | OK | PASS | PETG | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/pinion_JGA25_m2.0_z14_n_t7.stl` | `local/main` | plate_19 | 32.0×31.85×15.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/pinion_JGA25_m2.5_z12_n_t8.stl` | `local/main` | plate_19 | 35.0×35.0×16.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/pinion_N20_clamp_m2.0_z12_n.stl` | `local/main` | plate_22 | 28.0×28.0×13.5 | OK | PASS | PETG | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/pinion_N20_m2.0_z12_n_t7.stl` | `local/main` | plate_20 | 28.0×28.0×13.5 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/spacer_p0_h4mm_m4.stl` | `local/main` | plate_20 | 12.0×12.0×4.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/spacer_p1_h14mm_m4.stl` | `local/main` | plate_20 | 12.0×12.0×14.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/gears/stl/spacer_p2_h24mm_m4.stl` | `local/main` | plate_21 | 12.0×12.0×24.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `cad/hydraulics/stl/01_clamp_dual_base.stl` | `local/main` | plate_32 | 22.0×80.0×13.7 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/01_clamp_dual_cap.stl` | `local/main` | plate_33 | 22.0×58.0×13.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/01_clamp_gasket_tpu.stl` | `local/main` | plate_35 | 16.45×16.6×21.4 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/01_clamp_single_base.stl` | `local/main` | plate_33 | 22.0×52.0×13.7 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/01_clamp_single_cap.stl` | `local/main` | plate_33 | 22.0×32.0×13.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/01_clamp_thumbscrew_m3.stl` | `local/main` | plate_34 | 14.74×14.8×10.8 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/02_junction_cross.stl` | `local/main` | plate_31 | 52.0×75.8×26.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/hydraulics/stl/02_junction_end_barb.stl` | `local/main` | plate_31 | 51.9×44.0×26.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/02_junction_gland_collar.stl` | `local/main` | plate_33 | 22.0×30.0×8.6 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/02_junction_tee_detour.stl` | `local/main` | plate_32 | 62.0×59.9×26.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/hydraulics/stl/02_junction_tee_straight.stl` | `local/main` | plate_33 | 52.0×59.9×26.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/hydraulics/stl/02_junction_tpu_seal.stl` | `local/main` | plate_35 | 15.65×15.65×5.0 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/03_valve_body.stl` | `local/main` | plate_32 | 78.8×44.0×17.55 | OK | PASS | PETG | 0.16mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/hydraulics/stl/03_valve_bonnet.stl` | `local/main` | plate_33 | 30.0×30.0×18.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/03_valve_diaphragm_tpu.stl` | `local/main` | plate_35 | 30.0×30.0×2.6 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/03_valve_handwheel.stl` | `local/main` | plate_33 | 43.4×43.4×7.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/03_valve_stem.stl` | `local/main` | plate_32 | 11.2×11.2×26.3 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/hydraulics/stl/04_bulkhead_body.stl` | `local/main` | plate_34 | 25.4×22.0×66.8 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/04_bulkhead_gasket_tpu.stl` | `local/main` | plate_35 | 22.0×22.0×1.8 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/04_bulkhead_nut.stl` | `local/main` | plate_34 | 25.4×22.0×7.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/04_pump_clamp_bar.stl` | `local/main` | plate_30 | 16.0×58.0×7.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/04_pump_cradle.stl` | `local/main` | plate_30 | 124.0×84.0×22.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/04_pump_grommet_tpu.stl` | `local/main` | plate_35 | 19.0×19.0×12.3 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/05_drain_body.stl` | `local/main` | plate_32 | 71.8×36.0×27.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/05_drain_cap.stl` | `local/main` | plate_33 | 27.07×21.73×15.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/05_drain_gasket_tpu.stl` | `local/main` | plate_35 | 11.6×11.6×2.0 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/05_fill_bleed_body.stl` | `local/main` | plate_32 | 71.8×38.0×27.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/05_fill_bleed_cap.stl` | `local/main` | plate_33 | 23.74×23.8×13.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/05_fill_bleed_gasket_tpu.stl` | `local/main` | plate_35 | 13.6×13.6×2.0 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/05_reservoir_body.stl` | `local/main` | plate_31 | 117.8×64.0×22.6 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/05_reservoir_gasket_tpu.stl` | `local/main` | plate_35 | 76.0×54.0×2.0 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/hydraulics/stl/05_reservoir_lid.stl` | `local/main` | plate_31 | 76.0×54.0×4.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/06_drip_gutter_endcap.stl` | `local/main` | plate_33 | 16.5×36.0×22.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/06_drip_gutter_segment.stl` | `local/main` | plate_31 | 162.0×42.5×32.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/06_drip_sponge_carrier.stl` | `local/main` | plate_30 | 75.0×39.0×24.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/06_drip_sump_window.stl` | `local/main` | plate_32 | 92.0×73.4×54.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/hydraulics/stl/06_pump_drip_tray.stl` | `local/main` | plate_30 | 145.9×74.0×36.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/assemblies/ASM_artery_valve_complete.stl` | `local/main` | *(skip)* | 30.0×30.0×36.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/pneumatics/stl/assemblies/ASM_lung_drive_complete.stl` | `local/main` | *(skip)* | 273.52×252.73×31.0 | OVERSIZE_REDESIGN | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/assemblies/ASM_throat_voice_complete.stl` | `local/main` | *(skip)* | 84.0×72.15×32.1 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A01_lung_bellows_tpu.stl` | `local/main` | plate_29 | 152.0×30.0×108.0 | OK | PASS | TPU 95A | 0.16mm / 2w / 0% | None |
| `cad/pneumatics/stl/lung_drive/A02_bellows_base_frame_petg.stl` | `local/main` | plate_26 | 174.0×163.0×28.0 | TIGHT_FIT | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A03_bellows_moving_platen_petg.stl` | `local/main` | plate_27 | 174.0×27.0×28.0 | TIGHT_FIT | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A04_crank_drive_gear_24t_petg.stl` | `local/main` | plate_27 | 64.75×64.75×20.0 | OK | PASS | PETG | 0.16mm / 4w / 35% | None |
| `cad/pneumatics/stl/lung_drive/A05_motor_pinion_12t_petg.stl` | `local/main` | plate_28 | 34.75×34.75×18.0 | OK | PASS | PETG | 0.16mm / 4w / 35% | None |
| `cad/pneumatics/stl/lung_drive/A06_walking_beam_rocker_petg.stl` | `local/main` | plate_27 | 138.0×22.0×14.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A07_conrod_and_pushrod_petg.stl` | `local/main` | plate_27 | 82.0×31.5×6.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A08_airway_y_manifold_petg.stl` | `local/main` | plate_26 | 67.04×62.73×26.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/pneumatics/stl/lung_drive/A09_leak_valve_needle_knob_petg.stl` | `local/main` | plate_26 | 38.3×17.8×24.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/pneumatics/stl/lung_drive/A10_bellows_clamp_ring_petg.stl` | `local/main` | plate_26 | 152.0×30.0×4.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/throat_voice/B01_voice_chassis_base_petg.stl` | `local/main` | plate_26 | 78.0×58.0×15.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | Tree (auto, build plate only) |
| `cad/pneumatics/stl/throat_voice/B02_voice_mini_bellows_tpu.stl` | `local/main` | plate_29 | 30.0×20.0×34.0 | OK | PASS | TPU 95A | 0.16mm / 2w / 0% | None |
| `cad/pneumatics/stl/throat_voice/B03_voice_reed_box_petg.stl` | `local/main` | plate_28 | 51.0×42.5×25.6 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/throat_voice/B04_voice_pulleys_and_linkage_petg.stl` | `local/main` | plate_26 | 67.5×55.0×13.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/throat_voice/B05_voice_slipped_belt_tpu.stl` | `local/main` | plate_29 | 47.53×32.7×5.64 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/pneumatics/stl/throat_voice/B06_throat_strain_collar_petg.stl` | `local/main` | plate_26 | 54.0×70.4×42.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/throat_voice/B07_throat_servo_cam_mount_petg.stl` | `local/main` | plate_27 | 76.5×47.0×14.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/pneumatics/stl/throat_voice/B08_artery_valve_wheel_petg.stl` | `local/main` | plate_27 | 59.5×32.91×32.7 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `cad/structure/01_frame_extension/frame_corner.stl` | `local/main` | plate_03 | 92.0×82.0×75.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/01_frame_extension/frame_horiz.stl` | `local/main` | plate_03 | 160.0×18.0×75.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/01_frame_extension/frame_horiz_cable.stl` | `local/main` | plate_03 | 160.0×18.0×75.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/01_frame_extension/frame_horiz_vent.stl` | `local/main` | plate_03 | 160.0×18.0×75.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/01_frame_extension/frame_retainer.stl` | `local/main` | plate_03 | 24.0×32.0×12.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/01_frame_extension/frame_vert.stl` | `local/main` | plate_04 | 158.67×18.0×75.0 | OK | PASS | PLA+ | 0.2mm / 3w / 15% | None |
| `cad/structure/02_layer_plates/main_board_drill_jig.stl` | `local/main` | plate_08 | 154.0×154.0×14.0 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `cad/structure/02_layer_plates/plate1_tile_A_heart.stl` | `local/main` | plate_05 | 158.0×158.0×5.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/plate1_tile_B_eyes_center.stl` | `local/main` | plate_06 | 158.0×158.0×5.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/plate1_tile_C_lungs_right.stl` | `local/main` | plate_09 | 150.0×158.0×5.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/plate2_tile_A_front_left.stl` | `local/main` | plate_07 | 158.0×158.0×4.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/plate2_tile_B_front_right.stl` | `local/main` | plate_10 | 150.0×150.0×4.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/plate_splice_key.stl` | `local/main` | plate_09 | 34.0×16.0×3.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/standoff_10mm.stl` | `local/main` | plate_09 | 15.0×15.0×10.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/standoff_20mm.stl` | `local/main` | plate_09 | 15.0×15.0×20.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/02_layer_plates/standoff_30mm_cavity.stl` | `local/main` | plate_12 | 18.0×18.0×30.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/03_rear_cavity/cable_raceway_140mm.stl` | `local/main` | plate_12 | 140.0×20.0×14.0 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `cad/structure/03_rear_cavity/electronics_tray.stl` | `local/main` | plate_11 | 169.0×110.0×16.0 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `cad/structure/03_rear_cavity/motor_bracket_25mm.stl` | `local/main` | plate_11 | 64.0×44.0×27.5 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/03_rear_cavity/motor_bracket_n20.stl` | `local/main` | plate_12 | 38.0×22.0×18.0 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/03_rear_cavity/peristaltic_pump_mount.stl` | `local/main` | plate_12 | 110.0×80.0×18.95 | OK | PASS | PETG | 0.2mm / 4w / 25% | None |
| `cad/structure/04_wall_mounting/french_cleat_piece_section.stl` | `local/main` | *(skip)* | 158.0×10.0×48.0 | OK | PASS | PETG | 0.2mm / 4w / 15% | None |
| `cad/structure/04_wall_mounting/french_cleat_wall_section.stl` | `local/main` | *(skip)* | 158.0×10.0×48.0 | OK | PASS | PETG | 0.2mm / 4w / 15% | None |
| `cad/structure/04_wall_mounting/safety_tether_anchor.stl` | `local/main` | plate_12 | 54.0×28.0×10.0 | OK | PASS | PETG | 0.2mm / 4w / 15% | None |
| `cad/structure/04_wall_mounting/wall_spacer_pad.stl` | `local/main` | plate_13 | 32.0×32.0×10.0 | OK | PASS | TPU 95A | 0.2mm / 3w / 20% | None |
| `cad/structure/05_frame_adapter/frame_adapter_clip_corner.stl` | `local/main` | plate_12 | 62.0×62.0×8.95 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `cad/structure/05_frame_adapter/frame_adapter_clip_straight.stl` | `local/main` | plate_12 | 40.0×26.0×8.45 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `cad/structure/05_frame_adapter/frame_spacer_shim_pack.stl` | `local/main` | plate_11 | 96.0×24.0×3.0 | OK | PASS | PETG | 0.2mm / 3w / 15% | None |
| `print/fit_test_kit/fit_test_gear_carrier.stl` | `local/main` | plate_02 | 145.5×84.0×15.4 | OK | PASS | PETG | 0.16mm / 4w / 35% | None |
| `print/fit_test_kit/fit_test_gears_m150.stl` | `local/main` | plate_01 | 69.57×36.09×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `print/fit_test_kit/fit_test_gears_m175.stl` | `local/main` | plate_01 | 80.5×42.11×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `print/fit_test_kit/fit_test_gears_m200.stl` | `local/main` | plate_01 | 82.68×43.72×8.0 | OK | PASS | PLA+ | 0.16mm / 4w / 35% | None |
| `print/fit_test_kit/fit_test_inserts_holes.stl` | `local/main` | plate_02 | 136.0×48.0×10.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `print/fit_test_kit/fit_test_pipe_clamps.stl` | `local/main` | plate_02 | 166.0×23.2×12.0 | OK | PASS | PETG | 0.16mm / 4w / 25% | None |
| `print/fit_test_kit/fit_test_servo_pockets.stl` | `local/main` | plate_01 | 122.0×66.0×12.0 | OK | PASS | PLA+ | 0.16mm / 4w / 25% | None |
