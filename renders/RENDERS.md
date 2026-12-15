# HUMAN ON DISPLAY — Final Beauty Renders v2 (Worker W18b / W26 Art Direction)

Photorealistic Cycles CPU renders of the **HUMAN ON DISPLAY** 914 × 610 mm landscape biomechanical wall installation, updated for **v2 (`w18b-final-renders`)** with real CAD masters across all seven subsystems (`W5`, `W6`, `W7`, `W8`, `W9`, `W11`, `W15`), reconciled positions from `docs/integration_positions.json` and `docs/LAYOUT.md`, and the corrected **Quiet Dread** art direction from `docs/ART_DIRECTION.md` and `REVIEW_R2.md`.

---

## Render Inventory (10 Final Images — all ≥ 1600 px)

### Hero Angles (`renders/hero/`)
| File | Resolution | Description |
|---|---|---|
| `01_hero_gallery_3quarter.png` | 1920 × 1280 | Gallery 3/4 view showing ~90 mm wall relief, continuous matte-black shadow-box perimeter (`RM-7`), sheet-metal cover plates (`CP-1..3`), hammered steel ribs over real W8 heart, and recessed W9 bellows. |
| `02_hero_front_moody.png` | 1920 × 1280 | Straight-on moody gallery shot under warm-cool museum track lighting (2900K raking warm key + cool slate ambient fill + metallic specular kicker). |

### Detail Closeups (`renders/closeups/`)
| File | Resolution | Description |
|---|---|---|
| `03_closeup_heart_ribcage.png` | 1600 × 1200 | Real W8 NIH anatomical heart (`heart_master_solid.stl`) with SSS adipose shading, W15 backplate / sternum rail / TPU takeover shoe, 4 bent hammered/blued 6.3 mm mild-steel ribs (`RM-1`) clearing flesh by 5–7 mm, `V1` spine mark, and W5 gunmetal gears + brass escapement. |
| `04_closeup_dominant_eye.png` | 1600 × 1200 | Dominant 24 mm acrylic doll-eye optic (deep radial fibrous iris, collarette, dark limbal ring, corneal bulge) in a torn silicone flesh socket with crescent eyelids and thin amber serous seepage — W7 housing completely buried (zero bare square faceplate). |
| `05_closeup_pipe_highway.png` | 1600 × 1200 | Frosted lab-glass supply main + smoked dark-tinted return main, real W11 dual clamps (`01_clamp_dual_*`) with blackened M3 socket bolts (`RM-5`), W11 detour junction tees (`02_junction_*`), stainless jubilee clips (`RM-4`), brass barbs, and W8 `F4_drape_master.stl` flesh swallowing the highway. |
| `06_closeup_throat_corner.png` | 1600 × 1200 | Exiled plated-shut throat, real W9 voice machinery (`B02/B03/B04`) bolted directly to oxidised sheet-steel `CP-3` (no `B01` tray), real matte-black rubber O-ring belt (`RM-2`) draped slack off pulley, tarnished 72 × 20 mm `STOP TALKING` equipment tag (`RM-8`), real W11 `CLOSED` diaphragm valve (`03_valve_*`), severed trachea gap, and REV 4 cloudy eye behind the asymmetric steel shutter wheel. |
| `06b_closeup_crossed_eye_shroud.png` | 1600 × 1200 | Crossed-Out 24 mm acrylic eye aimed slightly off-target inside a continuous sculpted fleshy socket crossed by dark X-cuts and 4 curved rusted steel wire staples with focal dried oxblood at puncture points. |

### Lighting Study (`renders/lighting_study/`)
| File | Resolution | Description |
|---|---|---|
| `07_lighting_dark_inlets_red.png` | 1920 × 1280 | Evening dim-room study with 3 optional dim-red internal cavity LEDs (`hidden_eye_inlet`, `throat_inlet`, `top_center_inlet`). |
| `08_lighting_comparison_split.png` | 1920 × 1356 | 50/50 split comparison of standard warm-cool gallery lighting (left) vs optional dim-red dark-inlet lighting (right). |

### Booklet Diagram (`renders/diagrams/`)
| File | Resolution | Description |
|---|---|---|
| `09_annotated_composition_diagram.png` | 2560 × 1500 | Annotated composition & CAD-honesty map v2 with 16 numbered callouts, `[CAD]` vs `[RM]`/`[STAND-IN]` badges, dependency chain, W26 subtraction summary, and live audit footer. |

---

## Honest CAD vs. Stand-In / Real-Material Audit (`renders/cad_audit.json`)

Every render run writes `renders/cad_audit.json` directly from the loaded Blender scene.

### Real CAD STLs Loaded (36 groups)
- **W5 Gear Field & Mechanisms (`cad/gears/stl/`)**: 59 verified 3-plane gears converted from canonical Y-down `gear_layout.json` to Y-up board space (5 floating corner orphan static gears `STATIC_03..07` and the old 5-paddle REV4 occluder intentionally excluded per `docs/ART_DIRECTION.md`), plus 5 W5 mechanisms (`mech_escapement_anchor.stl`, `mech_cam_lobe_2l.stl`, `mech_cam_follower_arm.stl`, `mech_worm_screw_m2.stl`, `mech_worm_bracket.stl`).
- **W6 Structure (`cad/structure/02_layer_plates/`)**: `plate1_tile_A_heart.stl`, `plate1_tile_B_eyes_center.stl`, `plate1_tile_C_lungs_right.stl`.
- **W7 Eye Housings (`cad/eyes/stl/`)**: `dominant_housing.stl` (buried under torn flesh collar), `simple_housing.stl` (buried behind `CP-3`), `hidden_housing.stl` (tucked under `CP-2` overhang lip). Trapped eye omitted per W26 4-eye default.
- **W8 Anatomical Organs & Flesh (`cad/organs/stl/`)**: `heart_master_solid.stl`, `lung_R_big_master_solid.stl` + `lung_R_big_clamp_collar.stl`, `lung_L_small_master_solid.stl` + `lung_L_small_clamp_collar.stl`, and all 4 adipose flesh masters (`F1_web_master.stl`, `F2_gearcap_master.stl`, `F3_fatpad_master.stl`, `F4_drape_master.stl`).
- **W9 Pneumatics (`cad/pneumatics/stl/`)**: Lung bellows & crank drive (`A01_lung_bellows_tpu.stl` through `A06_walking_beam_rocker_petg.stl` + `A08_airway_y_manifold_petg.stl`, recessed behind `CP-2`) and Throat voice machinery (`B02_voice_mini_bellows_tpu.stl`, `B03_voice_reed_box_petg.stl`, `B04_voice_pulleys_and_linkage_petg.stl`, bolted directly to `CP-3`; `B01` tray and `B05` rigid TPU belt omitted per W26).
- **W11 Hydraulics (`cad/hydraulics/stl/`)**: Dual pipe clamps (`01_clamp_dual_base/cap.stl`), series detour & straight junction tees (`02_junction_tee_detour/straight.stl`), compliant pulse chamber (`07_pulse_housing_petg.stl`, `07_pulse_bulb_tpu.stl`), and throat artery diaphragm valve (`03_valve_body.stl`, `03_valve_bonnet.stl`, `03_valve_handwheel.stl`).
- **W15 Ribcage Hardware (`cad/ribcage/stl/`)**: `ribcage_backplate.stl`, `sternum_rail.stl`, `rocker_B.stl`, and `clamp_shoe_TPU.stl`.

### Real-Material Elements & Procedural Stand-Ins (9 groups)
- **RM-1**: 4 bent 6.3 mm mild-steel rod ribs (hammered, heat-blued, lightly rusted) mounted on exact W15 active rib planes `Y = [+46, +20, -6, -32]`.
- **RM-2**: Real matte-black Buna-N rubber O-ring belt draped genuinely slack off the W9 `B04` voice pulley.
- **RM-3**: Real oiled matte-black steel chain run over V-grooved pulleys (bottom-right).
- **RM-4 / RM-5**: Stainless steel jubilee worm-drive clips, tarnished brass barbs, and blackened M3/M4 socket-head cap screws across all plates, gears, and pipe clamps.
- **RM-6 / RM-7**: 3 oxidised sheet-steel cover plates (`CP-1`, `CP-2`, `CP-3`) with boolean inspection cutouts and continuous matte-black shadow-box perimeter frame over a dark industrial chassis board.
- **RM-8**: 72 × 20 mm tarnished `STOP TALKING` industrial equipment tag riveted near the severed throat + strictly 4 clinical paint-marker shop marks (`V1`, `Ø4.0 x2 ->`, `REV 4`, `CLOSED`).
- **Optical & Organic Stand-ins**: 4 acrylic 24 mm doll-eye optical spheres, sculpted flesh eye sockets/eyelids & asymmetric steel REV4 shutter wheel, ribbed cartilage bronchi & severed trachea, frosted/smoked 12 mm OD acrylic mains & silicone vessels, plated-shut throat column, fascia strands, 3-zone focal oxblood, translucent amber serous seepage, and dark machine oil.

---

## Reproducing the v2 Renders

Requires **Blender 4.2+** (Cycles CPU + OpenImageDenoise) and **Python Pillow**:

```bash
# Full-resolution v2 render set (1600px–1920px, 64 samples, denoised)
blender --background --python renders/scripts/render_all.py -- --samples 64 --scale 100

# Quick 40% verification draft
blender --background --python renders/scripts/render_all.py -- --shots hero_front closeup_heart --samples 24 --scale 40

# Regenerate annotated diagram v2 and lighting comparison split
python3 renders/scripts/annotate_diagram.py
```
