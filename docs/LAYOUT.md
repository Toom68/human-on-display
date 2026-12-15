# MASTER LAYOUT — single source of truth (mm, origin TOP-LEFT of 914x610 board face, X right, Y DOWN — image-style)
CONVENTION FIXED 2026-12-16: positions in this file were always written Y-down; the header was wrong.
NOTE: cad/gears/GEARMAP.md uses Y-UP (origin bottom-left). Convert: y_thisfile = 610 - y_gearmap.
Gravity/“down” in the real world = increasing y in this file.
All positions are FACE positions. Depth planes: P0 main board (z=0), front machinery planes P1=+12mm, P2=+24mm,
organ relief P3=+30-45mm, rear cavity z=-9..-39mm behind board.

## Organs & primary features
| feature | x | y | notes |
|---|---|---|---|
| heart center | 190 | 240 | half-relief, ~130mm tall, apex down-left, protrudes ~40mm |
| ribcage zone | 130-260 | 170-320 | backplate frame + W15 pivot/servo CAD; **bent 4–6mm mild steel rod ribs** (real metal, `docs/REAL_MATERIALS.md`), clearance 3-6mm |
| ratchet/escapement | 280 | 310 | ticked by heartbeat; first gear of train A |
| bellows unit | 554 | 280 | envelope ~152x150x28 actual W9 (shifted +14mm X per DECISIONS.md); **recessed behind dark steel cutaway plate `CP-2`** so only black pleated diaphragm + steel crank rod are glimpsed |
| lung BIG | 710 | 440 | half-relief ~150mm, rotates slightly off vertical |
| lung SMALL | 400 | 470 | half-relief ~110mm, lying ~sideways |
| throat | 855 | 140 | exiled upper-right; voice machine beside it at (830-890, 230-300) |
| voice bellows+reed | 872 | 260 | compact ~80x60x40 bolted direct to weathered steel plate `CP-3`/board (no rounded printed tray); **real rubber O-ring** slipped off pulley |
| trachea path | bellows(570,370) → visible run low z~22-26 bending right → DIVES behind CP-3 left edge (x=745,y~320) → hidden behind plate → torn end re-emerges (755,368)→tear(760,380) → throat stub(826,424)→throat(855,470) | 2 board clips at t=0.30/0.62 of visible run | violently torn mid-run; most of run hidden behind machinery (routed, not diagonal) |
| equipment tag (`STOP TALKING`) | 815-885 | 195-220 | **small tarnished stamped brass/aluminium industrial tag (60–80 × 18–24 mm)** near severed throat (alt: tucked in inner frame rebate), oil-dulled — discovered, not announced *(replaces 155 mm silver trophy plaque)* |

## Eyes — Recommended default: 4 eyes (user confirms in morning)
*All 60 × 60 mm square W7 PLA faceplates are **buried** under torn silicone flesh collars, oxidised steel aperture plates, or shadow cavities (`docs/FABRICATION.md` §6.3).*

| eye | x | y | status | type & optics |
|---|---|---|---|---|
| dominant | 370 | 140 | **active** | pan/tilt+lids, precise; **24 mm acrylic reborn eye (`MAT-A18`)**, buried under torn silicone flesh collar |
| REV4 | 795 | 330 | **active** | pan/tilt laggy + asymmetric industrial shutter wheel in front; **photo-lab macro human iris** (blue-grey, clouded), buried behind `CP-3` steel aperture |
| crossed-out | 110 | 470 | **active** | pan/tilt off-target; **24 mm acrylic reborn eye (`MAT-A18`)** behind **X-stapled fleshy silicone shroud** (real rusted steel staples) |
| hidden | 440 | 330 | **active** | reveal mechanism, deep matte-black shadow cavity behind `CP-2`; **photo-lab macro human iris** (pale grey-blue) |
| trapped | 505 | 250 | **CUT (recommended default — user confirms in morning)** | W25 firmware keeps code intact, config disables channel 7; resolves bellows/gear clashes & clutter. *(If re-enabled: pan-only, photo-lab dark brown/amber macro iris.)* |

## Architectural cover plates (real sheet metal — `docs/REAL_MATERIALS.md`)
2–3 asymmetric dark patinated mild-steel / brushed dark-aluminium plates (`0.95–1.6 mm`, blackened M3/M4 socket-head screws) creating layered industrial housing and 20–30 mm shadow cavities so the organism reads as trapped inside a machine chassis:

| ID | Zone (x, y) mm | Shape & cutout for fabrication | Architectural role |
|---|---|---|---|
| **CP-1** | `(60–175, 280–430)` | Irregular notched L-plate, rough Ø55 mm inspection cutout | Exposes Train A idler mesh; half-buries former orphan static gear `STATIC_03`; frames Crossed-Out shroud |
| **CP-2** | `(465–635, 195–415)` | Stepped cutaway shroud on P2 standoffs (`z≈+32–34 mm` over bare pipe run), ragged vertical slot `~80 × 110 mm` + notched relief around `(520, 365)` junction | **Recesses the 273 mm bellows housing** (showing only black pleated diaphragm + steel crank rod); forms shadow lip over Hidden eye `(440, 330)`; **physically bridges/swallows the bare Pipe Highway** at `x ≈ 550–620` (clearing the `(520, 365)` lung-big junction block, which extends to `z≈+36 mm`, and the `(650, 392)` return junction) |
| **CP-3** | `(745–895, 245–385)` | Oxidised steel aperture plate, bevelled Ø30 mm circular cutout at `(795, 330)` | **Buries REV4 square PLA bezel** behind shutter wheel; direct metal backing for throat voice pulleys/reed box (replaces `B01` tray); half-buries right-edge static gear |

## Pipe highway (series loop — W29 integrated, interrupted & webbed)
- Supply main: rigid clear 12mm OD horizontal at y≈365, x from 70 to 865, P2 plane front (lightly frosted near clamps with 0000 steel wool + grime to break gaming-PC gloss).
- Return main: parallel at y≈391 (26mm dual-rail spacing per W11; **smoked/dark-tinted** sleeve or darker return tube to differentiate from supply).
- **4 Dive-Behind / Swallowing Crossings (pipes never read as two continuous bars):**
  1. `CP-1` left steel bridge (`x ≈ 75–148`): stepped lower flange clamps over both mains.
  2. `P-d` flesh/fascia compression web (`x ≈ 225–288`, clearing `(300, 365)` junction): adipose tissue + pulled fascia strands grow **OVER** both mains.
  3. `CP-2` cutaway steel shroud (`x ≈ 548–628`, notched clear of `(520, 365)` & `(650, 391)` junctions): dark steel apron swallows both mains.
  4. `CP-3` right steel cuff (`x ≈ 780–842`): lower steel bracket clamps over both mains just before the right-end U-bend `(875, 378)` crowds the right frame edge.
- **Branch Events (visible W11 tees + stainless jubilee clips + brass barbs):**
  - `(155, 365)` → Heart lower aortic feed via Pulse Chamber #1 `(215, 342)` into Heart `(190, 240)`
  - `(300, 365)` → Lung Small `(400, 470)` + south branch to **W29 Inline Needle Valve `(312, 512)`** + upper capillary to `P-a`
  - `(520, 365)` → Lung Big `(710, 440)` via Pulse Chamber #2 `(585, 480)` + upper capillary to `P-e`
  - `(715, 365)` → Throat artery branch up to **CLOSED** diaphragm valve `(715, 290)` → greyed throat `(855, 140)`
  - `(430, 391)` & `(650, 391)` → Return-main collector tees receiving venous returns from both lungs & bottom capillary web
- **Thin Capillary Vessel Network (4 mm ID / 6 mm OD silicone, webbing entire board incl. bottom returns):**
  - `CAP-1` (upper-left arterial): Heart `(185, 185)` → `(120, 145) → (90, 95) → (200, 72)` → Dominant Eye `P-a` collar `(350, 125)`.
  - `CAP-2` (upper-right venous): Dominant Eye `(395, 145)` → behind flywheel `(510, 95) → (650, 130)` → `P-e`/`STATIC_02 (675, 220)` → throat valve stub `(715, 290)`.
  - `CAP-3` (left-edge pinned return): Heart apex `(160, 295)` → behind `CP-1` → pinned along left frame `(42, 340) → (36, 445)` → Crossed-Out Eye `(110, 470)` → `P-c (95, 575)`.
  - `CAP-4` (bottom-edge return highway): `P-c (130, 578)` → bottom edge `(240, 582)` → **Needle Valve `(312, 512)`** → under Lung Small `(400, 540)` → past **Tumbling Counter `(556, 534)`** (clears radar `(457, 580)`) → Lung Big `(685, 505)` → `(840, 568)` → climbs right edge `(882, 470)` → return end `(865, 391)`.
  - *(Hydraulic honesty note: live peristaltic flow runs through the strict series loop mains + organ detours; auxiliary `CAP-1..4` capillary runs are sealed static-filled dark-fluid silicone branches so they never starve the series loop.)*
- Pump (rear cavity behind ~(150,460) lower-left wet zone with board slot): pump → heart visual feed + Pulse #1 `(215,342)` → supply main → series detours → right-end `07_return_bend_guide_petg (875,378)` → return main → pump inlet.

## Gear sub-trains (W29 compressed 140-gear field, 116 verified meshes) & Static Gear Rule
- **TRAIN M1 "heart + left/bottom-left roots" (42 gears):** `M1_01_big_drive (308,195)` + ratchet `(280,310)` → extends south to `(304, 562)` (bottom edge) and west across `X=47..280` down the left edge around Crossed-Out Eye to `(62, 545)`. Driven by 28BYJ-48 stepper `(289.1, 143.2)`.
- **TRAIN M2 "upper-center + flywheel" (27 gears):** `M2_02_trapped_eye (505,250)` → extends up into upper-center band `(395–640, 55–220)` driving the **Ø76 mm spoked flywheel `(544.9, 77.0)`** near the top frame edge. Driven by 28BYJ-48 stepper `(469.6, 220.3)`.
- **TRAIN M3 "right + lower-center/right roots" (49 gears):** `M3_01_rev4_occluder (795,330)` → extends up into upper-right `(670–825, 58–220)`, south-west into lower-center `(480–650, 405–545)` driving the **3-drum Tumbling Counter `(556, 534)`** & **Cam-Tapper `(663.2, 488.6)`**, and south-east to the right edge `(862, 545)`. Driven by 28BYJ-48 stepper `(717.6, 189.6)`.
- **TRAIN M4 "upper-left worm slow" (17 gears):** `M4_01_worm_wheel (75,110)` → extends across the entire upper-left edge band `(48–330, 51–130)` above the ribcage. Driven by 28BYJ-48 stepper `(47.9, 110.0)`.
- **Static & jammed fossil gears (ZERO floating orphan gears):**
  - `STATIC_01_jammed_flesh (255, 395)` (Z=26 broken) and `STATIC_02_jammed_right (664, 234)` (Z=22 broken): flesh-jammed with 3 stripped teeth + surgical focal blood.
  - `STATIC_03_deep_ll (163, 537)` (Z=28 broken, `gear_jammed_broken_m2.0_z28.stl`): crushed inside Flesh `P-c` bottom-left corner spill.
  - Former orphan gears `STATIC_04..07` remain permanently deleted.

## Flesh patches (W29 extended compression spread — zero isolated islands)
*Sponge-stippled + pulled fascia strands; matte powdered except recessed wet crevices. Every patch bridges into adjacent machinery, pipes, or frame edges.*
| patch | zone | notes |
|---|---|---|
| P-a | (310-465, 38-175) top-center | **Presses against top inner frame edge** above Dominant Eye; pulled fascia webs bridge left into `M4_12`/`M1_00` and right into `M2_08`/`M2_15` |
| P-b | (590-745, 425-560) lower-right | Wraps Lung Big + Cam-Tapper `(663, 489)`; membrane webs stretch across `M3_17/M3_32` toward Tumbling Counter `(556, 534)` |
| P-c | (28-215, 465-592) bottom-left corner | Merges Crossed-Out Eye X-stapled shroud, **crushes `STATIC_03 (163, 537)`**, and **presses directly into both left (`X≈28`) and bottom (`Y≈590`) frame edges** |
| P-d | (215-315, 295-415) heart→ratchet→pipes | Compression bridge **growing OVER both Pipe Highway mains (`X=225–288`)**, swallowing `STATIC_01 (255, 395)` and webbing into ratchet `(280, 310)` |
| P-e | (640-765, 195-290) right-mid bridge | Swallows `STATIC_02 (664, 234)`, webs into `M3_06`/`M3_11` gears and torn trachea root |
| P-f | (35-135, 195-295) left-edge squeeze | Membrane bulge pressed between W15 ribcage left spine and **left inner frame wall (`X≈28`)**, pinning `CAP-3` capillary |

## Frame pressure points (W29 compression — the body doesn't fit)
| ID | Frame Edge & Coords | What Presses Against the Frame |
|---|---|---|
| **FP-1** | Top-center (`X=335–430, Y=18–45` & `X=505–585, Y=38–78`) | `P-a` adipose membrane pressed flat against top frame rebate; Ø76 mm spoked flywheel `(544.9, 77.0)` rim crowding within 38 mm of top wall |
| **FP-2** | Left & bottom-left (`X=18–55, Y=195–285` & `Y=475–588`) | `P-f` membrane + `CAP-3` tubing pinned tight to left wall; `P-c` corner spill wedged directly into bottom-left frame corner (`X=24, Y=588`) |
| **FP-3** | Right edge (`X=855–898, Y=110–175` & `Y=355–405`) | Exiled throat `(855, 140)`, `CP-3`/voice rig `(872, 260)`, and `07_return_bend_guide_petg (875, 378)` crowded flush against right rebate |
| **FP-4** | Bottom edge (`X=275–360, Y=555–592` & `X=520–605, Y=550–592`) | `M1_21_s6 (304, 562)`, `CAP-4` bottom capillary (`Y=582`), and Tumbling Counter `(556, 534)` crowding bottom rail (radar aperture `(457, 580)` kept unobstructed) |

## Little mechanisms (7 mechanisms — W29 complete)
escapement (280,310) | cam-tapper (663,489) tapping flesh P-b | worm drive (48,110)→(75,110) |
**real steel jack/roller chain run** (665-801,542-552, `docs/REAL_MATERIALS.md`) | twitch cable (480,300)→flesh P-a edge |
**W29 Ø76 mm spoked flywheel** (545,77) upper-center | **W29 4 mm bleed needle valve** (312,512) bottom-center-left | **W29 3-drum tumbling counter** (556,534) bottom-center

## Dark inlets (cavities between layer plates, ultra-matte black)
(440,330)r~70 hidden eye (under `CP-2` lip) | (880,300) throat depths | (490,120) top-center | (200,540) bottom-left

## Marker notes — 4 strictly clinical marks ONLY (R2 P0-2)
- `V1` on bent steel heart rib strut `(130–260, 170–320)`
- `Ø4.0 x2 →` shop dimension pointing to empty planned rib mount at `(130, 160)`
- `REV 4` on `CP-3` steel aperture near cloudy eye at `(770, 355)`
- `CLOSED` *(or stamped inspection mark)* beside throat artery valve at `(770, 300)`
- *(Deleted: tally marks `|||| |||`, `"v2?"`, and all edgy/narrative hard lines. Equipment tag `STOP TALKING` is at `(815–885, 195–220)` or inner frame rebate.)*

## Rear cavity placement (behind board, z negative)
MCU+PCA9685 tray (767,120) | PSU entry+kill switch bottom-right corner | pump (150,460) lower-left w/ board slot |
motor mounts per train: stepper (280,310), 37mm (300,180), N20 (560,300), N20 (480,100) |
cable raceways along bottom edge + right edge. Radar module behind board front-facing at (457,580)
center-bottom (must see through front opening — check material transparency!)
