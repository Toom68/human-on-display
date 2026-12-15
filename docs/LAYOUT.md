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
| trachea path | bellows(570,370) → torn(760,230) → throat(830,185) | — | severed mid-run |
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

## Pipe highway (series loop — integrated into the body, W29)
- Supply main: rigid clear 12mm OD horizontal at y≈365, x from 70 to 865, P2 plane front (lightly frosted near clamps with 0000 steel wool + grime to break gaming-PC gloss).
- Return main: parallel at y≈391 (26mm dual-rail spacing per W11; **smoked/dark-tinted** sleeve or darker return tube to differentiate from supply).
- **4 Pipe Dive / Re-Emerge Interruptions (breaks continuous horizontal bars):**
  1. **`CP-1` lower steel lip (`x ≈ 72–145`)**: left end of both mains dives behind the weathered steel edge of `CP-1` before emerging into the heart-feed clamp.
  2. **`P-d` flesh overgrowth (`x ≈ 235–292`)**: sculpted adipose membrane + pulled fascia strands grow directly over and clamp across both bare mains (clearing `(300, 365)` tee).
  3. **`CP-2` stepped cutaway shroud (`x ≈ 545–632`)**: dark steel bellows shroud bridges over and swallows both mains (notched clear of `(520, 365)` and `(650, 391)`).
  4. **`CP-3` / `P-e` right-side bridge (`x ≈ 755–815`)**: lower skirt of `CP-3` + creeping serous fascia membrane partially swallows both mains ahead of the right-end return bend `(875, 378)`.
- **Visible Branch Events (W11 junction tees):**
  - `(190, 365)` heart-feed tee → ascending aortic & coronary branches into Heart `(190, 240)` (via `07_pulse_housing_petg` at `(215, 342)`).
  - `(300, 365)` detour tee → Lung Small `(400, 470)` + lower-left capillary branch to `MECH_needle_valve (318, 548)`.
  - `(520, 365)` detour tee → Lung Big `(710, 440)` (via `07_pulse_housing_petg` at `(585, 480)`) + bottom-center capillary web.
  - `(715, 365)` straight tee → `03_valve_*` throat artery valve at `(715, 290)` turned **CLOSED** (administrative cutoff).
  - `(430, 391)` & `(650, 391)` return tees → bottom-edge venous capillary returns from both lungs & lower flesh patches back into the return main.
- **4 mm Silicone Capillary Vessel Network (`CAP-1..10`, 4 mm ID × 6 mm OD silicone):** webs outward from W11 barbs across every edge zone so circulation reads as a whole-body system (see `cad/hydraulics/HYDRAULICS.md` §3.6 for exact paths; decorative/sealed peripheral capillaries never starve the primary series loop).
  - `CAP-1` Heart upper aortic web: `(190, 200)` → `(145, 95)` → `(255, 52)` → `(345, 115)` (bridges top-left gears to Dominant Eye).
  - `CAP-2` Dominant Eye venous return: `(395, 160)` → `(465, 92)` → `(545, 68)` → dives behind `CP-2` top edge.
  - `CAP-3` Bottom-left corner return: `(190, 391)` → `(115, 435)` → `(52, 535)` → `(175, 578)` → `MECH_needle_valve (318, 548)` (pinned near bottom-left frame rebate `FP-2`).
  - `CAP-4` Bottom-edge central return: `MECH_needle_valve (318, 548)` → `(395, 558)` → `(430, 391)` (clears radar window `X=435..480, Y>=555`).
  - `CAP-5` Lung Small arterial/venous web: `(300, 365)` → `(365, 455)` → `(400, 470)` → `(430, 391)`.
  - `CAP-6` Bottom-center-right capillary loop: `(520, 365)` → `(525, 485)` → `(560, 568)` → `(650, 525)` → `(650, 391)`.
  - `CAP-7` Lung Big arterial/venous web: `(520, 365)` → `(585, 480)` → `(710, 440)` → `(650, 391)`.
  - `CAP-8` Bottom-right edge capillary: `(745, 475)` → `(845, 520)` → `(872, 435)` → `(865, 391)` (crowds right edge behind chain).
  - `CAP-9` Upper-right starved throat capillary (darkened/under-perfused): `(715, 290)` valve outlet → `(775, 215)` → `(855, 165)` throat.
  - `CAP-10` Top-right machine-flesh bridge: `(660, 215)` (`P-e`) → `(745, 78)` → `(845, 62)` (upper-right frame reach).

## Gear sub-trains (4 parallel steppers, 132 gears / 110 verified meshes — W29 Compression Pass)
- **TRAIN M1 (Heart/Left-South):** Anchor `M1_01_big_drive (308, 195)` m=2.5 Z=32 + upper-left cluster (`Y~40..195`) + **W29 Plane 0/1 south & west root branches** diving behind Pipe Highway into left edge (`X=49 mm`), bottom-left (`Y=564 mm`), and bottom-center-left void between Crossed-Out Eye & Lung Small. Driven by 28BYJ-48 stepper.
- **TRAIN M2 (Upper-Center + Flywheel):** Anchor `M2_02_trapped_eye (505, 250)` → upper-center field reaching `Y=49 mm` + coaxial Plane 2 **Ø72 mm weighted 6-spoke Flywheel (`MECH_flywheel`)** at `(581.7, 69.3)` crowding the top frame edge. Driven by 28BYJ-48 stepper.
- **TRAIN M3 (Right + Bottom-Center/Right):** Anchor `M3_01_rev4_occluder (795, 330)` + upper-right cluster reaching top-right corner `(845, 55)` + **W29 Plane 0/1 south branch** filling the entire bottom-center void (`X=485..650, Y=415..575`, clearing radar window), driving `MECH_cam_tapper (663, 489)` & ticking `MECH_tumbling_counter (560, 546)`, and extending to right/bottom-right corner `(855, 555)`. Driven by 28BYJ-48 stepper.
- **TRAIN M4 (Upper-Left Slow Worm):** 20:1 worm wheel `(75, 110)` + **W29 top-left corner & top-edge extensions** reaching `(46, 68)` and `Y=27 mm` top edge. Driven by 28BYJ-48 stepper.
- **Static & jammed fossil gears (ZERO floating orphan gears):**
  - All 5 static gears have 3 intentionally stripped teeth and are either crushed in flesh or half-buried under cover plates: `STATIC_01_jammed_flesh (255, 395)` (`P-d`), `STATIC_02_jammed_right (700, 210)` (`P-e`), `STATIC_03_cp1_fossil (118, 368)` (under `CP-1` cutout), `STATIC_04_pc_fossil (178, 540)` (`P-c` spill), and `STATIC_05_pb_fossil (635, 495)` (`P-b`).

## Flesh patches & membrane webs (sponge-stippled + pulled fascia strands; matte powdered except recessed wet crevices — W29 extended)
| patch | zone | notes |
|---|---|---|
| P-a | `(310–455, 35–165)` top-center | extends upward toward top frame edge above Dominant Eye; pulled fascia strands reach into M2 upper gears; clear of bottom-centre radar `(457, 580)` |
| P-b | `(595–730, 440–565)` lower-right | wraps around Lung Big, crushes `STATIC_05_pb_fossil (635, 495)`, tapped by `MECH_cam_tapper (663, 489)` |
| P-c | `(18–215, 495–595)` bottom-left corner | merges with Crossed-Out eye X-stapled shroud, crushes `STATIC_04_pc_fossil (178, 540)`, **presses directly against inner bottom-left frame rebate (`FP-2`)** |
| P-d | `(220–315, 295–430)` heart→ratchet→pipes | thick membrane web + fascia strands bridging Heart to Ratchet, swallowing Pipe Highway (`x≈235–292`) and `STATIC_01_jammed_flesh` |
| P-e | `(675–770, 175–265)` + `(755–805, 350–405)` upper-right | crushes `STATIC_02_jammed_right (700, 210)`, stretches fascia webs across M3 gears and creeps over right-side Pipe Highway (`x≈755–805`) |
| P-f | `(125–240, 20–95)` top-left edge | thin adipose membrane web bridging M4/M1 top gears, **pressed against top-left frame rebate (`FP-4`)** |

## Frame pressure points (W29 Compression Thesis — the body does not fit)
| ID | Edge / Zone `(x, y)` mm | What presses against the inner frame rebate |
|---|---|---|
| **FP-1** | Top-center `(545–620, 15–35)` | `MECH_flywheel` (Ø72 mm at `(581.7, 69.3)`) + `M2_21..24` top gears crowd within ~33 mm of top frame wall |
| **FP-2** | Bottom-left corner `(15–95, 520–595)` | `P-c` flesh spill + `M1_35` gear teeth + `CAP-3` bottom-left silicone capillary loop press flush against left & bottom inner frame rebates |
| **FP-3** | Right edge `(855–899, 110–395)` | Exiled Throat `(855, 140)`, `CP-3` oxidised steel edge, W9 voice rig `(872, 260)`, and `07_return_bend_guide (875, 378)` pin tubing & plates against right frame wall |
| **FP-4** | Top-left corner `(15–70, 35–160)` | `M4` worm drive bracket `(47.9, 110)`, `M4_06_tl_corner`, and `P-f` membrane web crowd into the top-left frame corner |

## Little mechanisms (W29 complete set)
escapement `(280, 310)` | cam-tapper `(663, 489)` tapping flesh P-b | worm drive `(47.9, 110)` |
**real steel jack/roller chain run** `(665–801, 542–552)` (`docs/REAL_MATERIALS.md`) | twitch cable `(480, 300)` → flesh P-a edge |
**weighted spoked flywheel** `MECH_flywheel (581.7, 69.3)` (W29) | **inline capillary needle valve** `MECH_needle_valve (318, 548)` (W29) | **3-wheel tumbling counter** `MECH_tumbling_counter (560, 546)` (W29)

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
