# HUMAN ON DISPLAY — Beauty Renders, Lighting Study & Composition Diagram (W18)

Headless Blender 4.2.5 LTS (Cycles CPU + OpenImageDenoise) visualization pipeline for **HUMAN ON DISPLAY** (`914 x 610 mm` landscape wall-mounted biomechanical installation, `~90 mm` total depth).

---

## 1. Render Inventory

All renders are generated reproducibly by `renders/scripts/render_all.py` and `renders/scripts/annotate_diagram.py`.

| # | File | Resolution | Description |
|---|------|------------|-------------|
| 01 | `renders/hero/01_hero_gallery_3quarter.png` | 1920 x 1280 | **Hero 3/4 Gallery View** — Wall-mounted on dark charcoal gallery wall, warm raking track spotlight showing 90 mm depth, 3-plane gear field, half-relief silicone organs, and clear pipe highway. |
| 02 | `renders/hero/02_hero_front_moody.png` | 1920 x 1280 | **Hero Front Moody View** — Straight-on gallery lighting matching the D5 composition (`914 x 610 mm` face). |
| 03 | `renders/closeups/03_closeup_heart_ribcage.png` | 1600 x 1200 | **Heart & Half-Built Ribcage Close-up** — Glossy silicone heart, 4 curved steel ribs clearing flesh by 5–7 mm, `V1` strut marker note, empty mount holes, W5 heartbeat escapement ratchet, and arterial splices. |
| 04 | `renders/closeups/04_closeup_dominant_eye.png` | 1600 x 1200 | **Dominant Eye Close-up** — Newest revision eye (no REV stamp): clear cornea, green iris, fleshy lids, real W7 eye housing standoffs, glistening adipose flesh, and adjacent W5 steel/brass gears. |
| 05 | `renders/closeups/05_closeup_pipe_highway.png` | 1600 x 1200 | **Pipe Highway & Splice Close-up** — Clear rigid supply (bright red) + return (dark venous) mains in black flange clamps, barb/jubilee-clip organic vessel splices, and flesh-jammed dead gear (`G10`). |
| 06 | `renders/closeups/06_closeup_throat_corner.png` | 1600 x 1200 | **Exiled Throat Corner Close-up** — Plated-shut greyed throat, real W9 voice machine with drive belt slipped off its pulley, real W9 red valve wheel turned CLOSED, empty dry throat artery, torn ribbed trachea, and REV 4 cloudy eye behind the W5 5-tooth occluding gear. |
| 07 | `renders/lighting_study/07_lighting_dark_inlets_red.png` | 1920 x 1280 | **Internal Dim-Red Accent Lighting Study** — Same board in low evening room ambient with 4 dim crimson LEDs recessed inside dark inlets (hidden-eye cavity, throat recess, top-center plate cavity, lower-left `v2?` cavity). |
| 08 | `renders/lighting_study/08_lighting_comparison_split.png` | 1920 x 1356 | **Side-by-Side Lighting Comparison** — Split frame comparing standard gallery track spotlight (left) vs. internal dim-red dark-inlet lighting (right). |
| 09 | `renders/diagrams/09_annotated_composition_diagram.png` | 2480 x 1460 | **Annotated Top-View Composition Diagram (Booklet)** — Clean orthographic top-view render with 16 numbered callouts, subsystem legend, dependency chain (`HEART -> MACHINE -> LUNGS`), and silencing summary. |

---

## 2. Honest CAD vs. Procedural Stand-In Audit

Every object in the scene is tracked programmatically in `renders/cad_audit.json` at render time. Nothing procedural is presented as final production CAD.

### Real CAD STLs Loaded (14 groups, 109 STL instances)

| Subsystem | Source | Files / Count |
|-----------|--------|---------------|
| **W5 Verified 3-Plane Gear Field** | `cad/gears/layout/gear_layout.json` + `cad/gears/stl/` (`main`) | **65 gears** across Planes 1, 2, and 3 (43 verified meshes, including 5-tooth REV4 occluding gear, z32 trapped-eye ring gear, escapement wheel, and broken-tooth jammed gears) |
| **W5 Little Mechanisms** | `cad/gears/stl/` (`main`) | `mech_escapement_anchor.stl`, `mech_cam_lobe_2l.stl`, `mech_cam_follower_arm.stl`, `mech_worm_screw_m2.stl`, `mech_worm_bracket.stl`, plus **32x** `mech_chain_link_8mm.stl` |
| **W6 Structure Layer Plates** | `cad/structure/02_layer_plates/` (`main`) | `plate1_tile_A_heart.stl`, `plate1_tile_B_eyes_center.stl`, `plate1_tile_C_lungs_right.stl` |
| **W7 Eye Housings** | Sibling branch `origin/w7-eyes` (resolved via `cad/eyes/stl/` or `HOD_EXTRA_CAD_DIR`) | `dominant_housing.stl`, `trapped_housing.stl` |
| **W9 Pneumatics / Throat Assemblies** | Sibling branch `origin/w9-pneumatics` (resolved via `cad/pneumatics/stl/` or `HOD_EXTRA_CAD_DIR`) | `ASM_artery_valve_complete.stl`, `ASM_throat_voice_complete.stl` (includes mini bellows, reed box, pulleys, and slipped belt) |

> **Note on sibling-branch CAD (W7 & W9):** When `w18-renders` was generated, `origin/w7-eyes` and `origin/w9-pneumatics` had not yet been merged into `main`. Their STLs were extracted locally into `/tmp/extra_cad` and loaded via `config.resolve_cad()`. Once those branches merge into `main`, `config.py` will automatically load them directly from `cad/eyes/stl/` and `cad/pneumatics/stl/` with zero script changes.

### Procedural Stand-Ins (9 groups — NOT final CAD)

| Subsystem | Why Stand-In | Notes |
|-----------|-------------|-------|
| **Backing board, Kmart poster frame & matte-black depth extension** | No frame STL yet | Procedural dark-stained planked timber backing + mitered walnut frame + matte-black PETG rear depth extension matching `914 x 610 x 90 mm` spec. |
| **Anatomical silicone heart & half-built steel ribcage** | No heart/ribcage STL in repo yet | Sculpted multi-lobe half-relief silicone heart + 4 curved steel ribs clearing flesh by 5–7 mm + empty bolt mounts. |
| **Lung accordion bellows** | W9 `A01/A02` STL uses a larger side-mounted envelope that did not fit the central composition footprint | Procedural vertical pleated matte-black TPU bellows at `(475, 298)` with crank linkage. |
| **Silicone lungs, bronchi & torn trachea** | No organ/airway STL in repo yet | Sculpted half-relief multi-lobe big + small lungs (`(710, 170)` and `(400, 140)`), ribbed cartilage bronchi, and violently torn trachea mid-run. |
| **5 Optical Eyeballs & lids** | W7 provides housings/gimbals, not eyeball optics/silicone lids | Procedural sclera, shaded iris, pupil, clear refractive cornea dome, fleshy lids (dominant), rusted X-cut staples (crossed-out), and clouded iris (REV4). |
| **Pipe highway & organic vessel splices** | No W11 pipe STL merged into `main` yet | Clear acrylic supply/return mains (`Y = 245 / 218 mm`) with internal arterial-red & dark-venous fluid cylinders, matte-black flange clamps, brass barb/jubilee-clip transitions, and organic vessels. |
| **Plated-shut throat column** | W9 provides the voice machine & valve, not the silicone larynx | Procedural greyed under-perfused throat tissue with 3 bolted steel suppression plates. |
| **Gunky flesh patches, jammed-gear flesh & blood** | Finishing/hand-sculpting stage | Procedural wet glistening adipose flesh blobs (`P-a`..`P-d`), flesh choking dead gears, gravity blood runs, seam pools, and centrifugal spatter dots. |
| **STOP TALKING plaque & maker's marker notes** | Finishing/engraving stage | Procedural brushed silver plate (`STOP TALKING`) + white industrial-marker notes (`V1`, `REV 4`, `v2?`, `drill 4mm x2 ->`, tally marks). Marker wording remains placeholder per `AGENTS.md`. |

---

## 3. Reproducing & Updating Renders as CAD Evolves

### Prerequisites
- **Blender 4.2+ LTS** (headless CPU; Cycles + OpenImageDenoise). On Linux:
  ```bash
  curl -LO https://download.blender.org/release/Blender4.2/blender-4.2.5-linux-x64.tar.xz
  tar -xf blender-4.2.5-linux-x64.tar.xz
  ```
- **Python 3 + Pillow** (`pip install pillow`) for `annotate_diagram.py`.

### Render All Shots
```bash
# Full-resolution (1920x1280 heroes/lighting/topview, 1600x1200 closeups) at 64 Cycles samples:
/path/to/blender --background \
  --python renders/scripts/render_all.py -- \
  --shots all --samples 64 --scale 100

# Generate the annotated booklet diagram + side-by-side lighting comparison:
python3 renders/scripts/annotate_diagram.py
```

### Useful CLI Flags (`render_all.py`)
- `--shots <list|all>` — subset of `hero_3q`, `hero_front`, `closeup_heart`, `closeup_eye`, `closeup_pipe`, `closeup_throat`, `lighting_red`, `topview_base`.
- `--samples <int>` — Cycles samples (e.g. `24` for quick draft checks, `64` for review, `128+` for print).
- `--scale <int>` — resolution percentage (`50` for fast iteration, `100` for full 1920x1280 / 1600x1200).
- `--save-blend <path>` — optionally dump the assembled `.blend` file for interactive inspection.
- `HOD_EXTRA_CAD_DIR` — optional env var pointing to a directory containing sibling-branch STLs before they merge into `main`.

---

## 4. Honest Limitations & Next Visual Polish Opportunities

- **Nothing here has been physically tested yet.** Materials (especially silicone translucency, gel-stained Kmart MDF frame finish, and biocide-treated red fluid appearance in clear acrylic tubing) are physically plausible Cycles approximations, not measured optical samples.
- **Coordinate unification:** `docs/LAYOUT.md` uses bottom-left Y-up coordinates while `concepts/sketches/D5_final.png` uses SVG Y-down. `renders/scripts/config.py` converts between them explicitly (`svg_to_board` / `board_to_world`) so real W5/W6 CAD aligns with the D5 composition.
- **Replacing stand-ins:** As W7 (eyes), W8 (heart/ribcage), W9 (pneumatics/bellows), W10 (silicone organs), and W11 (hydraulics) merge final STLs into `cad/`, update `build_scene.py` to load them via `self._place_stl(...)` and re-run `render_all.py` — `renders/cad_audit.json` will automatically update to reflect the newly integrated CAD.
