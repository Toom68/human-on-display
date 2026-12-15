# RIBCAGE.md — Heart ribcage + takeover clamp (worker W15)

Status: **CAD complete and validated in software. Nothing has been printed, assembled or tested with a real servo, spring or silicone heart.** Everything about feel, noise and fit is a prediction until the test coupon and a dry-fit are done.

## 1. What it is

Four steel-look ribs (R4–R7) arch over the left-centre of the heart from a vertical "spine" on its left. Six empty spine posts (R0–R3 above, R8–R9 below) and six empty sternum posts on the right show where the machine still means to put ribs. One servo, one cam, one spring stage:

- **Tense:** ribs R5–R7 close 2.5° (tip travel 5.5–5.7 mm). R4 (the largest rib, which carries the clamp) closes 1.3° (3.0 mm).
- **Takeover:** R4 alone keeps closing until its TPU shoe sits on the heart surface. Only the spring pushes it there, so the force stays below about 0.25 N.
- **Rest:** every rib is 5.5–7.0 mm clear of the heart envelope.

**Same servo channel, two-stage cam.** The takeover clamp needs no second servo. The cam stack has two tracks. One track drives the R5–R7 comb and stops changing after 75°. The other drives R4 and keeps going from 105° to 165°. The firmware commands:

| servo angle | pose |
|---|---|
| 0° | rest |
| 90° | tense |
| 180° | takeover |

Ribs and pivot are coordinated by the servo and cam only. Nothing here is driven by the heart. The heartbeat-to-ratchet link belongs to another worker and is also staged in firmware.

### Key principle: spring closes, cam releases
The spring pushes the lever up, which closes the ribs. The cam pushes the lever down, which opens them. The servo can therefore **never** push a rib into the heart. If a rib meets silicone, the rib simply stops there and the cam lifts off its follower. The contact force is whatever the spring gives at that point and has nothing to do with servo torque. The same thing makes it fail safe: if the cam slips or breaks, the ribs settle onto the heart with spring force only (≤0.25 N for the recommended spring).

## 2. Coordinates and interfaces

Board coordinates follow `docs/LAYOUT.md`: origin at the top-left of the 914×610 face, X to the right, **Y down**, and Z out of the board front face (main board front is z=0).

| item | value |
|---|---|
| Heart proxy (fit-check envelope) | half-ellipsoid centred at (190,240), 104 × 130 mm, **40 mm** protrusion |
| Spine pivot axis | vertical line x=100, z=13, y 180–309 (M3 rod) |
| Rib planes (13 mm pitch) | y = 186 + 13·i, i = 0..9. Present: R4 y=238, R5 251, R6 264, R7 277 |
| Sternum rail (empty posts ×6) | x=256, y = 186..251 |
| Footprint on board | spine plate x 26–130 / y 176–322; drive cover x 26–88 / y 188–270; tie x 130–236 / y 312–322; rail x 250–262 / y 172–264 |
| Max height above main board | R4 crown z=51.0; drive cover 47 (including rivet heads) |
| **Ratchet/escapement zone (other worker)** | circle centre (280,310), **R45 kept completely free**. Nearest W15 part: tie boss at (229,316.5), 51 mm from centre |
| Ratchet interface anchor | M3 insert in `bottom_tie` boss at (229,316.5), top face z=8. A bracket from the escapement can bolt there to sit in register with the ribcage |
| Electrical | 1× 3-wire servo lead through the Ø9 hole at (46,205) into the rear cavity |

### Integration conflicts — the orchestrator must resolve these (not fixed here)
1. **Gear layout overlaps the ribcage footprint.** `cad/gears/layout/gear_layout.json` says "origin bottom-left", but its anchors are written in LAYOUT's Y-down values (e.g. the escapement at (280,310)). Either way it is read, plane-0/1 gears land on W15 parts:
   - Read as Y-down: M4 worm train (75,310) r22, (88,274) r24 and (123,254) r20 sit on the spine plate and pivot line. STATIC_01 (255,215) r28 overlaps the sternum rail and the rib tips.
   - Read as Y-up converted: the M1 "c190" cluster lies directly under the heart.

   The ribcage zone in LAYOUT.md is x 130–260. The ribs physically need a pivot left of the heart (x≈100) and a drive beside it. The M4 gears need to move about 40 mm left or down, or the drive needs to move to the rear cavity (see §9).
2. **Depth stack disagreement.** LAYOUT.md allows about 51 mm in front of the main board (P3 organ relief +30–45). `cad/structure/STRUCTURE.md` puts organs at 83–94 mm from the wall with the main board front at 57.5, which is only about 36.5 mm. A 40 mm heart with ribs over it needs about 51 mm. Fix options: recess the heart base about 10 mm into a board cutout, or deepen the stack. The ribs also pass through the machinery-plate planes (P1 z+10..13.5, P2 z+22.5..25.5), so those plates need a cutout over x 26–262 / y 172–322.

## 3. Parts list (print)

All parts are under 180 mm. The largest is `spine_plate` at 104 × 146 × 19. No part needed splitting. The bottom tie joins the spine plate with a **dovetail plus an M3 bolt** (it is a separate part to keep the plate within the bed and to keep the ratchet anchor adjustable).

| STL | material | orientation as exported | qty | notes |
|---|---|---|---|---|
| `rib_R4_largest_clamp` | PETG (or PLA+) | rib lying flat (rib side on bed) | 1 | has clamp saddle + radial M3 insert |
| `rib_R5`, `rib_R6` | PETG/PLA+ | flat | 1 each | curvature follows heart section at their plane |
| `rib_R7_bent_misfit` | PETG/PLA+ | flat | 1 | outer 45% kinked 6° outward, rear root hole re-drilled as a slot |
| `rocker_B` | PETG | flat side (z=8 face) down | 1 | R4 hub + stub + lever |
| `comb_R5_R7` | PETG | flat side down | 1 | one rigid part carrying R5–R7, so they move as one |
| `spine_plate` | PETG | as is | 1 | 6 fixed empty posts, spring cups, inserts, board holes |
| `bottom_tie` | PETG/PLA | as is | 1 | dovetail into the plate, ratchet anchor boss |
| `sternum_rail` | PETG/PLA | as is | 1 | 6 empty posts with insert holes |
| `cam_stack` | **PETG** | horn face up | 1 | two cam tracks + horn pocket (horn arms trimmed to R10.5) |
| `servo_mount` | PETG | as exported (wall flat) | 1 | slotted foot ±2 mm in Y |
| `drive_cover` | PLA/PETG | upside down | 1 | riveted-plate look, lever slots |
| `clamp_shoe_TPU` | **TPU 95A** | flat face down | 1 | Ø12, domed face |
| `spring_preload_shims` | PLA | as is | 1 set | spring shims 0.5/1/1.5/2 + rib-root lift shims 0.5/1/1/2 |
| `test_coupon_tolerances` | same as plates | as is | 1 | **print this first** |
| `heart_proxy_fitcheck` | any (vase mode OK) | as is | optional | 40 mm envelope for dry fit |

Slicer suggestions: 0.2 mm layers; 4 walls on the ribs, rockers and cam (the bores and cam surface are wall-only); 25% gyroid infill. No supports needed. The rib root and B saddle are flat to the bed; the bores in the hubs are teardrops.

## 4. Hardware

| item | qty | source | price (AUD inc GST) | status |
|---|---|---|---|---|
| Feetech FS90 9g servo (180°, 22.5×12.1×22.4 mm) | 1 | [Core Electronics](https://core-electronics.com.au/feetech-fs90-1-5kgcm-micro-servo-9g.html) | $5.70 (in stock, checked 2026-12-16) | verified listing |
| M3×4 brass heat-set inserts, 50 pack (OD 4.2) | ~30 used | [Core Electronics](https://core-electronics.com.au/brass-heat-set-inserts-for-plastic-m3-x-4mm-50-pack.html) | $12.05 | verified listing |
| M3 pan-head screws 12 mm (25 pk) / 16 mm (25 pk) | ~20 | [Core Electronics search](https://core-electronics.com.au/catalogsearch/result/?q=m3+heat-set+insert) | $4.85 / $6.55 | seen in search results; check exact listing |
| M3 threaded rod, ≥140 mm (pivot) + 2 nyloc nuts + washers | 1 | hardware store | — | **UNVERIFIED** (Bunnings blocked automated checks) |
| M3 button-head screw + M3 nut (cam follower, adjustable) | 1 | — | — | **UNVERIFIED** |
| Compression spring OD ≤7 mm, ID ≥2.8 mm, free length 14–18 mm, soft (~0.1–0.2 N/mm) ×2 | 2 | **salvage from ballpoint pens** (free) or spring assortment | — | **UNVERIFIED** (no AU listing verified) |
| Servo PWM / 5 V | — | from the project's PCA9685 + PSU | — | per firmware worker |

Shipping at Core Electronics showed "$7+ standard / $11+ express".

## 5. Motion study

The data comes from `motion/motion_table.csv` (servo angle 0–180° in 1° steps), produced by `src/motion.py`. Clearance is the minimum signed distance from rib or shoe geometry to the 40 mm heart envelope, sampled at the rib's slab faces and the heart's widest section in that slab.

![travel](motion/travel_vs_servo.png)

| part | rest clearance (mm) | tense tip travel (mm) | tense clearance (mm) | takeover tip travel (mm) | takeover clearance (mm) | angle at which it would touch (°) |
|---|---|---|---|---|---|---|
| R4 | 7.0 | 3.0 | 4.8 | 5.4 | 3.0 | 4.12 |
| R5 | 6.0 | 5.7 | 1.7 | 5.7 | 1.7 | 3.53 |
| R6 | 5.8 | 5.6 | 1.7 | 5.6 | 1.7 | 3.55 |
| R7 | 5.5 | 5.5 | 2.7 | 5.5 | 2.7 | 4.78 |
| shoe (on R4) | 3.7 | – | 1.7 | – | 0.0 (touching) | 2.35 |

Cam schedule (both tracks; ramps are cosine-smoothed, so velocity is zero at each end):

| servo angle | what happens |
|---|---|
| 0–15° | rest dwell (flat) |
| 15–75° | tighten: comb 0→2.5°, R4 0→1.3° |
| 75–105° | tense dwell (flat) |
| 105–165° | takeover: R4 alone goes 1.3→3.6° *commanded*. The shoe touches at **2.35°**. After that the cam leaves the follower, with up to 1.8 mm lift-off, so the shoe is spring-held only |
| 165–180° | takeover dwell |

Rib-tip travel is approximately linear in the commanded rib angle: about 2.3 mm per degree for R5–R7 and about 2.3 mm per degree for R4. See the CSV for exact values per degree.

### Contact force (spring stage)
Spring arm is 32 mm (spring at x=68); follower arm is 42 mm. Contact force is:

\[ F_{contact} = F_{spring}\cdot \frac{32}{r_{contact}} \]

| case | spring | contact arm | contact force |
|---|---|---|---|
| Takeover shoe, recommended spring (k=0.15 N/mm, free 16 mm, installed 10 mm) | 0.70 N | 95 mm | **0.24 N (≈24 gf)** |
| Any main rib touching (oversize heart), recommended spring | 0.6 N | 117 mm | 0.17 N |
| R7 tip region touching | 0.5 N | 72 mm | 0.22 N |
| **Worst case: stiff spring (k=0.5 N/mm, free 20 mm), nearest contact** | 5 N | 72 mm | **2.2 N (≈225 gf)**. Still not crushing, but visibly dents soft silicone. Do not use a stiff spring |

Gravity adds nothing: the pivot axis is vertical on a wall-mounted board, so rib weight acts along the axis.

The servo load is tiny. Peak cam torque is about 2.7 N·mm (0.03 kg·cm), against the FS90's 0.5 kg·cm continuous rating. At every dwell the cam surface is concentric (zero slope), so the spring cannot back-drive the servo. **PWM can be switched off at every hold**, which removes hold buzz.

## 6. Assembly

Do one step at a time and dry-fit before gluing or inserting anything.

1. **Print `test_coupon_tolerances` first.**
   - Push M3 rod through the four teardrop bores (3.2/3.3/3.5/3.6). The fixed spine posts use 3.3 (snug), the rockers 3.6 (free).
   - Heat-set inserts into the five holes (3.8–4.2). Default is 4.0.
   - If your printer differs, change `rod_fix_d`, `rod_rot_d` and `insert_d` in `src/ribcage.py` and re-run `python3 src/ribcage.py && python3 src/validate.py`.
2. Heat-set inserts:
   - spine plate: 6 posts × 2, servo foot × 2, cover tabs × 4
   - rocker_B ×2 (stub) +1 (lever tip)
   - comb ×6 (stubs) +1 (lever tip)
   - sternum rail ×6
   - tie ×1
   - R4 saddle ×1, pressed from the outside of the rib
3. Slide `bottom_tie` into the spine plate dovetail and bolt it. Bolt the spine plate to the main board through its 6 holes (M3, with nuts in the rear cavity).
4. Fit the 2 springs into the cups over the guide pins. Start uncut; check length in step 8.
5. Pivot stack: feed the M3 rod down from the top through posts R0–R3. Then add `rocker_B` (lever pocket over spring 1), then `comb_R5_R7` (pocket over spring 2), then posts R8–R9. Put a thin M3 washer in each 1 mm gap and a nyloc nut at each end, finger-tight plus ¼ turn. The rockers must swing freely with no axial wobble.
6. Bolt the ribs onto the stubs (M3×12 into the inserts) with lift shims if needed. R7 goes on the slotted hole with its misfit showing; let it sit 1 mm off-true.
7. Servo:
   - Centre it (1500 µs) and fit the double-arm horn **trimmed to 10.5 mm per side** into the cam stack pocket. Screw through the horn into the spline. The index notch should point straight up (+Z) at "0°".
   - Mount the servo in `servo_mount` with its own screws, then slide the mount on its slotted foot until the cam tracks sit centred over the two follower screws.
8. Follower and spring setup:
   - Screw the button-head M3 into each lever-tip insert, with a jam nut under the head.
   - At servo 0° set each head so it just touches its cam track **with the spring compressed to about 10 mm** (ribs at rest).
   - Lock the jam nut. Add spring shims under the spring if preload is too low.
9. Fit the TPU clamp shoe: an M3×12 through the R4 saddle insert from outside, with the tip self-tapped about 2 mm into the shoe. Set the shoe face 3.5–4 mm off the heart at rest.
10. Fit `drive_cover` (4 × M3). The levers pass through its side slots.

## 7. Servo setup, adjustment and firmware notes

- **Slow and silent.** Sweep 15→75° over 1.5–3 s using small steps (≤0.5° per 20 ms). Keep takeover at 105→165° just as slow. Then **detach PWM** (or set the PCA9685 channel to 0 duty) about 300 ms after reaching any dwell angle (0, 90 or 180). The dwells are flat, so nothing moves when power is off.
- **Damping:** put silicone damping grease (thick) on the pivot rod and between hubs. Put a felt dot at the top of each cover lever slot as a soft overtravel stop. Cosine ramps mean the follower has zero velocity at each end of a move, so there is no endstop impact.
- **Rest clearance:** check every rib with feeler strips or folded paper at 3, 4 and 5 mm. Target is 5–6 mm for R5–R7 and about 7 mm for R4. If the cast heart is taller than 40 mm, raise ribs with lift shims (0.5/1/2 mm) under the rib root. If it is lower, the ribs look loose, so shave the shims off instead. Each 1 mm of shim raises the crown by 1 mm.
- **Tense amount:** a longer cam follower screw gives less tension travel; shorter gives more, as long as the spring stays compressed. Changing the profile means editing `phi_t_deg` / `phi_Bt_deg` / `phi_B_deg`.
- **Clamp feel:** screw the shoe in or out. For **non-contact** "threat only", stop the shoe about 1 mm short at 180°. For a "touching but compliant" look, let it reach. It is spring-limited either way.
- **Fault vs art:** if a rib does not return at 0°, the follower has lost contact with the cam (spring too weak or bound pivot). That is a real fault, not behaviour. Test mode: sweep 0→90→180→0 at 2°/s and watch both followers stay on their tracks until 105°.

## 8. Painting and weathering (steel look on PLA/PETG)

1. Prep:
   - Sand the layer lines on the rib faces (240→400). The edges can stay slightly crude because the machine made these.
   - Use filler primer (rattle can), then a gloss black base.
2. Metal: dry-brush gunmetal or graphite powder for a forged look. Rub on a little silver along the high edges only. Bolt heads stay real M3 steel.
3. Rust: stipple burnt umber + orange-oxide acrylic sparsely at the rib roots, bolt heads and the bent R7. Then add a tiny bit of rust pigment or cinnamon-tone pigment powder in the crevices. Keep the cam, followers, pivot and any surface that slides **clean and paint-free**.
4. Blood/flesh contact: darker old-blood wash where the rib arches nearest the heart and on the shoe (the shoe has "pressed" before). Gravity runs go in the +Y (down) direction from the shoe.
5. Marker notes: "V1" on R4's root strut, arrows and "→" at the empty posts R0–R3, and a measurement like "6mm?" near the sternum rail. Test the marker under your clear coat first.
6. Finish: matte clear coat over everything except a tiny wet-gloss on the shoe/heart contact.

## 9. Renders

The renders are proxy-geometry previews (matplotlib, flat-shaded; heart is the 40 mm envelope):

| pose | file |
|---|---|
| rest | ![](renders/pose_rest.png) |
| tightened (tense) | ![](renders/pose_tightened.png) |
| clamped (takeover) | ![](renders/pose_clamped.png) |
| rest with drive cover | ![](renders/pose_rest_cover.png) |
| sections at each rib plane (rest / tense / takeover outlines) | ![](renders/sections_rib_planes.png) |
| cam tracks | ![](motion/cam_profiles.png) |

## 10. Honest status / what still needs physical testing

- **Validated in software:** every STL is watertight, winding-consistent, positive-volume and within 180³ (trimesh; see `validation_report.json`). There is no interference between any parts at rest, tense or takeover (`motion/interference.json`, manifold boolean check, servo body model included). Clearances and forces come from the geometry above.
- **Not validated:**
  - The FS90 ear/shaft offsets are nominal, so measure your servo (`SV` dict). The slotted foot gives ±2 mm.
  - Pen-spring rates vary 3× or more, so measure k: kitchen scale + ruler, press 2 mm, read grams.
  - The real cast heart will not be an ellipsoid. Re-check clearance on the real casting using shims.
  - Rocker play on an M3 rod in PETG may wobble about 0.3–0.5° and spoil a 2.5° motion. If so, sleeve the bore with 4 mm OD brass tube (UNVERIFIED part).
  - Servo noise during 1–3 s slow sweeps is still audible. FS90 plastic gears are quiet but not silent, so quietness needs a listening test.
  - The drive could move to the rear cavity (servo behind the board, pushrod through a slot) to free board space for the gear field. That is not implemented.
- **Not part of W15:** the heart itself, the ratchet, and firmware.
