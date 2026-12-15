# HUMAN ON DISPLAY — Final Beauty Renders v3 (Worker W29 Compression Pass / W18b Pipeline)

Photorealistic Cycles CPU renders of the **HUMAN ON DISPLAY** kinetic biomechanical horror wall installation (`914 × 610 × ~90 mm` landscape, continuous matte-black shadow-box perimeter) built from the **real W8/W15/W9/W11/W7/W5/W6/W29 production CAD STLs**, canonical positions from `docs/integration_positions.json` and `docs/LAYOUT.md`, the W29 Compression Pass (full-frame gear density, integrated vascular system, extended flesh spread, and 4 frame-pressure zones), and the R2 restraint & real-material directives from `docs/ART_DIRECTION.md` and `docs/REAL_MATERIALS.md`.

---

## Render Catalogue (All 1600 px+ / 1920 px+)

| # | File | Resolution | Subject & W29 Compression Upgrades |
|---|------|-----------|-----------------------|
| 1 | `renders/hero/01_hero_gallery_3quarter.png` | 1920 × 1280 | **Hero 3/4 Gallery View (W29)** — dim warm-cool gallery lighting, continuous matte-black shadow-box frame, 113-gear 3-plane compressed field reaching all 4 frame edges, W29 flywheel/needle valve/tumbling counter, 4 pipe dives behind `CP-1..3` & `P-d`, 4 mm silicone capillary web, 4 frame-pressure points (`FP-1..FP-4`), zero floating orphan gears |
| 2 | `renders/hero/02_hero_front_moody.png` | 1920 × 1280 | **Hero Front Moody View (W29)** — full-frame compressed organism straining against its frame: 113 meshing/fossil gears across top/bottom/left/right edge bands, integrated Pipe Highway diving behind `CP-1`, `P-d`, `CP-2`, and `CP-3`, 4 mm capillary arcs webbing all organs & edges, extended flesh (`P-a..P-f`), restrained W26 focal blood |
| 3 | `renders/closeups/03_closeup_heart_ribcage.png` | 1600 × 1200 | **Heart & Bent Steel Ribcage** — real W8 anatomical heart (`heart_master_solid.stl`) inside real W15 backplate/mounts + hammered/heat-blued 6.3 mm mild-steel rod ribs, `clamp_shoe_TPU` saddle, empty planned rib mounts, `V1` and `Ø4.0 x2 ->` clinical marks, W5 escapement, W29 upper/left compressed gear roots & capillaries |
| 4 | `renders/closeups/04_closeup_dominant_eye.png` | 1600 × 1200 | **Dominant Eye (24 mm Acrylic)** — deep hazel-green fibrous iris + warm collarette + dark limbal ring + optical corneal bulge, W7 square housing 100% buried under sculpted almond eyelids & torn adipose flesh collar (`P-a` + `FP-3` pressing against top frame rail), W29 upper-center artery branch |
| 5 | `renders/closeups/05_closeup_pipe_highway.png` | 1600 × 1200 | **Pipe Highway & Biology Boundary (W29 Integrated)** — frosted lab-glass supply main (deep oxblood) + smoked return main diving behind `CP-1` steel flange and swallowed by `P-d` flesh web (`F1_web_master.stl`), W11 dual clamps, junction tees, brass barbs & stainless jubilee clips, `STATIC_01` jammed fossil with surgical focal blood |
| 6 | `renders/closeups/06_closeup_throat_corner.png` | 1600 × 1200 | **Exiled Throat, Voice Rig & REV4** — plated-shut greyed throat, tarnished 72 × 20 mm `STOP TALKING` equipment tag, real W9 voice rig (`B02..B04`) bolted directly to `CP-3` with real black rubber O-ring belt slipped off pulley, W11 red diaphragm valve turned `CLOSED`, violently torn trachea, REV4 behind `CP-3` aperture & asymmetric steel shutter, W29 top-right gear roots & `CP-3` pipe dive |
| 7 | `renders/closeups/06b_closeup_crossed_eye_cp1.png` | 1600 × 1200 | **Crossed-Out Eye, `CP-1` & `FP-1` Compression** — 24 mm warm amber-brown acrylic eye peering off-target through X-stapled fleshy shroud, buried W7 housing, `P-c` corner flesh spill pressing against bottom-left frame rail (`FP-1`), W29 Inline Needle Valve on bottom capillary return arc, `CP-1` pipe dive flange |
| 8 | `renders/lighting_study/07_lighting_dark_inlets_red.png` | 1920 × 1280 | **Dim-Red Dark-Inlet Lighting Study (W29)** — low evening gallery ambient with dim crimson internal LEDs tucked inside the 3 dark shadow cavities (hidden eye under `CP-2`, throat recess, top-center pocket) across the W29 compressed field |
| 9 | `renders/lighting_study/08_lighting_comparison_split.png` | 1920 × 1356 | **Side-by-Side Lighting Comparison (W29)** — warm-cool gallery track lighting (left) vs dim-red dark-inlet accent study (right) |
| 10 | `renders/diagrams/09_annotated_composition_diagram.png` | 2480 × 1460 | **Annotated Composition Diagram v3 (W29)** — clean orthographic view with 16 numbered subsystem callouts, dependency chain, W29 compression & R2 restraint summary, and live CAD honesty audit |

---

## Honest Real-CAD vs. Procedural Stand-In Audit

Every run of `renders/scripts/render_all.py` writes `renders/cad_audit.json` enumerating every imported STL and every procedural/real-material stand-in.

### Real Production CAD STLs Loaded (51 CAD groups / 187 STL instances)

| Subsystem | Real CAD Files Loaded | Notes |
|-----------|----------------------|-------|
| **W8 Organs & Flesh** | `heart_master_solid.stl`, `lung_R_big_master_solid.stl`, `lung_R_big_clamp_collar.stl`, `lung_L_small_master_solid.stl`, `lung_L_small_clamp_collar.stl`, `F1_web_master.stl` (×5: `P-a`, `P-d`, `P-e`, `P-f`, `FP-3`), `F2_gearcap_master.stl` (×3: `STATIC_01`, `STATIC_02`, `FP-4`), `F3_fatpad_master.stl`, `F4_drape_master.stl` (×3: `P-c`, `FP-1`, `FP-2`) | Real NIH-derived anatomical half-relief organ masters & W29 extended cast flesh patches pressing against frame edges |
| **W15 Ribcage** | `ribcage_backplate.stl`, `rocker_B.stl`, `comb_R5_R7.stl`, `clamp_shoe_TPU.stl` | Real W15 mounting/drive geometry paired with bent 6.3 mm mild-steel rod ribs per `docs/REAL_MATERIALS.md` |
| **W9 Pneumatics** | `A01_lung_bellows_tpu.stl`, `A02_bellows_base_frame_petg.stl`, `A03_bellows_moving_platen_petg.stl`, `A04_crank_drive_gear_m2_30t_petg.stl`, `A05_motor_pinion_m2_15t_petg.stl`, `A06_walking_beam_rocker_petg.stl`, `B02_voice_mini_bellows_tpu.stl`, `B03_voice_reed_box_petg.stl`, `B04_voice_pulleys_and_linkage_petg.stl`, `B06_throat_strain_collar_petg.stl` | Bellows recessed behind `CP-2`; voice rig bolted directly onto `CP-3` (`B01` tray and `B05` rigid belt omitted per art direction) |
| **W11 Hydraulics** | `01_clamp_dual_base.stl` (×6), `01_clamp_dual_cap.stl` (×6), `02_junction_tee_detour.stl` (×3), `02_junction_tee_straight.stl` (×2), `07_pulse_housing_petg.stl`, `07_pulse_bulb_tpu.stl`, `07_return_bend_guide_petg.stl`, `03_valve_body.stl`, `03_valve_bonnet.stl`, `03_valve_stem.stl`, `03_valve_handwheel.stl` | Placed at canonical `integration_positions.json` coordinates; printed thumbscrews replaced by blackened M3 socket-head cap screws |
| **W5 + W29 Gear Field & Mechanisms** | **113 verified 3-plane gears** (92 meshes, 9 coaxials, 4 compressed fossils) from `cad/gears/stl/` + `mech_escapement_anchor.stl`, `mech_cam_lobe_2l.stl`, `mech_cam_follower_arm.stl`, `mech_worm_screw_m2.stl`, `mech_worm_bracket.stl` + **W29 added STLs:** `mech_flywheel_r31.stl`, `mech_needle_valve_body.stl`, `mech_needle_valve_stem.stl`, `mech_counter_frame.stl`, `mech_counter_wheel_10t.stl` (×3), `mech_counter_pawl.stl` | Canonical Y-down -> Y-up; zero floating orphan gears; extended spoke/hole lightening cutouts down to `Z >= 20` |
| **W7 Eye Housings** | `dominant_housing.stl`, `simple_housing.stl` (×2), `hidden_housing.stl` | Buried 100% beneath torn flesh collars / `CP-3` steel aperture / `CP-2` shadow cavity so zero bare square faceplates appear |
| **W6 Structure** | `plate1_r1_c1.stl`, `plate1_r1_c3.stl`, `plate1_r2_c4.stl` | Recessed dark structural sub-plates |

### Procedural & Real-Material Elements (9 Stand-In Groups)

| Element | Implementation | Why |
|---------|---------------|-----|
| Matte-black shadow-box frame, dark chassis backing & `CP-1..3` sheet-metal cover plates | Parametric `bmesh` plates with real geometric inspection cutouts | Represents bought frame + black bookcloth/alu wrap + hand-snipped 0.95–1.6 mm oxidised sheet steel (`RM-7`) |
| Bent 6.3 mm mild-steel ribcage rods | Procedural curved steel bars at exact W15 `ACTIVE_RIB_YS` planes | Represents cold-bent hammered & heat-blued mild steel rods (`RM-1`) replacing printed ribs |
| Real steel roller/jack chain run | Procedural interlocking oiled steel links & pins | Represents bought steel chain (`RM-3`) |
| Real black rubber O-ring slipped belt | Procedural sagging catenary loop | Represents bought rubber O-ring belt (`RM-2`) replacing rigid printed `B05` |
| 4 Optical eyeballs, almond eyelids & X-stapled flesh shroud | Procedural veined sclera, recessed concave fibrous iris, optical acrylic corneal dome (`IOR 1.49`), sculpted silicone shroud & 4 rusted steel staples | Represents bought 24 mm acrylic reborn doll eyes + macro eyes + cast silicone shrouds (Trapped eye cut per default) |
| Frosted lab-glass supply main, smoked return main, brass barbs, stainless jubilee clips & organic vessels | Procedural glass tubes, oxblood/venous fluid cores, brass/stainless hardware | Represents bought borosilicate/frosted acrylic tubes & real stainless hose clamps (`RM-4`) |
| Ribbed cartilage bronchi, torn trachea & plated-shut throat column | Procedural anatomical curves & blued steel suppression plates | Connects real W8 lungs to W9 throat collar |
| Pulled fascia strands, amber serous seepage & 3 surgical focal blood zones | Procedural translucent amber droplets & matte/wet oxblood pools | Implements R2 blood restraint (~65% reduction) & `B4-serous` seepage |
| Tarnished 72 × 20 mm `STOP TALKING` equipment tag & 4 clinical marks | 3D stamped brass/alu tag + 4 paint-marker strings (`V1`, `Ø4.0 x2 ->`, `REV 4`, `CLOSED`) | Replaces trophy plaque, tallies, and `"v2?"` per `docs/ART_DIRECTION.md` |

---

## Reproducing the v2 Renders

```bash
# Blender 4.2.5 LTS (Cycles CPU + OpenImageDenoise + AgX)
/home/ubuntu/blender/blender --background \
    --python renders/scripts/render_all.py -- --shots all --samples 48 --scale 100

# Annotated diagram v2 (2480x1460) & lighting comparison split (1920x1356)
python3 renders/scripts/annotate_diagram.py
```
