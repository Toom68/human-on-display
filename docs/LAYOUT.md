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

## Pipe highway (series loop — partially swallowed)
- Supply main: rigid clear 12mm OD horizontal at y≈365, x from 70 to 865, P2 plane front (lightly frosted near clamps with 0000 steel wool + grime to break gaming-PC gloss).
- Return main: parallel at y≈391 (26mm dual-rail spacing per W11; **smoked/dark-tinted** sleeve or darker return tube to differentiate from supply).
- **Partial swallowing (2 crossings, clearing all junction blocks):** (1) flesh web/patch (`P-d` / `P-c` bridge at `x ≈ 220–285`, clearing the `(300, 365)` junction) grows over and clamps across both bare mains; (2) dark steel cover plate `CP-2` overlaps/clamps across both bare mains at `x ≈ 550–620` (notched clear of the `(520, 365)` lung-big junction block, whose body extends ±12 mm to `z≈+36 mm`) so the highway does not cleanly bisect the canvas into upper/lower shelves.
- Pump (rear cavity behind ~(150,460) lower-left wet zone with board slot): pump → heart visual feed (+ optional soft silicone pulse chamber) → supply main →
  series detours: tee-flange (300,365) down to lung-small zone; tee-flange (520,365) to lung-big zone;
  throat branch valve at (770,365)→(770,300) CLOSED; end of supply main loops into return main at x≈865; return main drains back to pump inlet.
- Junction flanges at (300,365), (520,365), (650,392), (430,392), valve at (770,300). Real stainless jubilee clips + brass barbs + blackened socket screws (`docs/REAL_MATERIALS.md`).

## Gear sub-trains (3 parallel, per W4 topology) & Static Gear Rule
- TRAIN A "heart train": ratchet (280,310) → cluster around (190-330, 300-430) → extends to center.
  Driven by 28BYJ stepper. Tick-synced.
- TRAIN B "lung train": drive gear (300,180)r40 → (430,280)r30 → bellows crank. Driven by 37mm gearmotor.
- TRAIN C "field train": center-right dense coverage (480-700, 200-450) incl occluding shutter-wheel drive *(Trapped-eye gear `(505, 250)` becomes passive idler/cover-plate pocket while Trapped eye is disabled)*. Driven by **GA12-N20 DC gearmotor** via TB6612FNG (`docs/WIRING.md` §2 Option A, active firmware baseline; optional future upgrade to 28BYJ-48 + ULN2003 + MCP23017 per Option B / W22 once an MCP23017 stepper driver is added to `hal_esp32.h`).
- TRAIN D "rogue slow": sparse upper gears (60-900, 60-180) slow independent. **GA12-N20 DC gearmotor** via TB6612FNG (Option A active firmware baseline; optional future 28BYJ-48 + MCP23017 upgrade per Option B / W22).
- **Static & jammed gears (ZERO floating orphan gears):**
  - `STATIC_01 (255, 215)` and `STATIC_02 (720, 215)`: flesh-jammed with 3 stripped teeth + surgical wet blood (`BL-1`/`BL-2`).
  - **Orphan static gears (`STATIC_03..07`) DELETED as floating corner gears:** no decorative isolated gears glued onto empty board. If any static gear teeth are kept for visual density, they **must** be repositioned to either (a) sit **half-buried under cover plates `CP-1`, `CP-2`, or `CP-3`** (peeking out of an inspection cutout as part of a stalled sub-train), or (b) be **crushed inside flesh patches `P-b` or `P-c`** with stripped teeth and amber serous seepage.

## Flesh patches (sponge-stippled + pulled fascia strands; matte powdered except recessed wet crevices)
| patch | zone | notes |
|---|---|---|
| P-a | (330-450, 60-160) top-center | membrane web w/ holes; clear of bottom-centre radar `(457, 580)` |
| P-b | (600-700, 440-545) lower-right | over gears near lung big; tapped by cam-tapper `(663, 489)` |
| P-c | (16-180, 500-600) bottom-left corner (**W29 expanded**) | merges with Crossed-Out eye X-stapled shroud; spills over `STATIC_03 (175, 525)` and **presses flat into bottom-left frame corner (`FP-1`)** |
| P-d | webs heart→ratchet→pipes (`x≈240–310`) | thin veins + fascia strands partially swallowing Pipe Highway |
| **P-e** *(W29)* | `(220-325, 14-56)` top-left-center edge | thin adipose/fascia membrane bridging `M4` top-edge gears and **bulging against top frame rebate (`FP-2`)** with amber serous seepage |
| **P-f** *(W29)* | `(470-555, 455-515)` bottom-center-right | membrane web bridging `M3` south gears between Small Lung and Tumbling Counter (clears bottom-center radar `(457, 580)`) |
| **P-g** *(W29)* | `(805-875, 45-115)` top-right throat bridge | pale under-perfused fascia drape bridging `M3` top-right gears to the exiled Throat |
| **BR-Cap** *(W29)* | `(865, 535)` bottom-right corner | flesh cap half-swallowing bottom-right edge gear `M3_46_br_s` against frame edge (`FP-4`) |

## Little mechanisms (incl. W29 Compression Pass additions)
- Heart escapement `(280, 310)` P2 | Cam-tapper `(663.2, 488.6)` P2 tapping flesh `P-b` (amber serous bruise)
- Worm drive vertical `(47.9/75.0, 110.0)` P1 | **Real steel jack/roller chain run** `(665, 552) → (801, 542)` P2 (`docs/REAL_MATERIALS.md`) | Twitch cable `(480, 300)` → flesh `P-a` edge
- **W29 Upper Spoked Flywheel (`MECH_flywheel_upper`)** — `(544.9, 77.0)`, P2 coaxial on `M2_23_p1_fly_hub` (Ø76 mm, 5-spoke heavy rim, driven continuously by Train M2)
- **W29 Inline Capillary Needle Valve (`MECH_needle_valve`)** — `(312.0, 512.0)`, P2 (printable PETG body + brass-finished knurled T-knob spliced into 4 mm silicone capillary bottom-edge return `C-1a/b`)
- **W29 3-Drum Tumbling Counter (`MECH_tumbling_counter`)** — `(556.0, 534.0)`, P1/P2 (3-window dark steel frame + 3 numbered drums driven beside `M3_32_bc_w6` in lower-center gear cluster, clear of radar `(457, 580)`)

## 4 mm Silicone Capillary / Thin-Vein Network (W29 Compression Pass)
4 mm ID × 6 mm OD translucent silicone tubing webbing every organ and edge quadrant back to the Pipe Highway mains (`y=365` supply / `y=391` return) using existing W11 4 mm barbs + miniature dark-steel saddle clips. All live liquid runs remain on the front/wet side, physically isolated from the rear MCU/PCA9685 tray `(767, 120)` and bottom-right PSU entry.

| Run ID | Type | Canonical Path `(X, Y)` Y-down | Hydraulics / Visual Role |
|---|---|---|---|
| **C-1a** | Venous return | `(110, 495) → (145, 535) → (210, 558) → (268, 554) → (300, 512)` | Bottom-left return from Crossed-Out Eye / `P-c` spill into **Needle Valve** `(312, 512)` |
| **C-1b** | Venous return | `(324, 512) → (415, 558) → (505, 550) → (605, 568) → (705, 562) → (805, 555) → (865, 520)` | Bottom-edge capillary return sweeping under Tumbling Counter & chain run toward right edge |
| **C-2** | Arterial feed | `(206, 200) → (235, 138) → (278, 102) → (325, 104) → (354, 128)` | Heart upper arch artery weaving through `M1`/`M4` gears to Dominant Eye `(370, 140)` |
| **C-3** | Venous arc | `(425, 118) → (465, 62) → (555, 36) → (655, 38) → (745, 58) → (815, 95)` | Top-edge venous arc pinned under steel clips at `y=36` (`FP-2`) spanning above Flywheel to Throat edge |
| **C-4** | Arterial/venous pinch | `(148, 286) → (78, 338) → (36, 388) → (40, 445) → (70, 488) → (92, 528) → (78, 568)` | Heart left wall artery pinched against **left frame wall (`FP-3`)** down into `P-c` corner spill |
| **C-5a/b** | Venous returns | `(370, 488) → (342, 448) → (360, 412) → (400, 396)` & `(432, 480) → (462, 440) → (455, 405) → (436, 394)` | Paired Small Lung venous capillaries splicing back into Return Main (`y=391`) |
| **C-6** | Venous loop | `(755, 468) → (815, 476) → (862, 478) → (882, 446) → (870, 408) → (855, 394)` | Big Lung right-edge return pressed against **right inner frame (`FP-4`)** into Return Main U-bend |
| **C-7a/b** | Arterial/venous pair | `(238, 272) → (258, 294) → (278, 310) → (312, 338) → (354, 355)` & `(236, 286) → (266, 326) → (300, 358)` | Heart → Ratchet → Pipe Highway (`P-d` web) twin capillaries |
| **C-8** | Venous edge | `(115, 132) → (65, 168) → (40, 215) → (36, 268) → (42, 322)` | Upper-left capillary threading behind Worm Drive along left inner frame wall |
| **C-9** | Dry/starved branch | `(755, 198) → (798, 162) → (835, 125)` | Darkened starved capillary trailing up from `M3` toward the cut-off Throat |

## Frame Pressure Points (W29 Compression Pass — Design Elements)
At **4 intentional perimeter points**, machinery, flesh, and silicone vessels physically crowd or press against the inner Kmart frame rebate (`x=0..914, y=0..610`) so the organism reads as forcibly compressed inside a frame too small to hold it:
- **FP-1 — Bottom-Left Corner Crush `(16–85, 520–598)`:** `P-c` adipose/fascia spill presses flat into the bottom-left frame corner (`x≈22, y≈565`), swallowing `STATIC_03` and pinning capillary `C-1a` under a blackened steel retainer clip at `(202, 560)`.
- **FP-2 — Top-Edge Membrane & Capillary Bulge `(245–660, 14–40)`:** `P-e` membrane crowds the top frame rebate at `(272, 34)` with amber serous seepage while top capillary `C-3` and `M4`/`M2` gear roots (`y≈40–52 mm`) are clamped hard against the upper shadow-box wall by dual steel clips at `(460, 38)` and `(660, 38)`.
- **FP-3 — Left-Edge Capillary Pinch & Gear Roots `(34–65, 108–460)`:** Capillary `C-4` is pinned flat against the left inner frame wall at `(38, 392)` alongside `M4` worm drive (`x=47.9`) and `M1_30..35` left-edge gear roots (`x≈48–60 mm`).
- **FP-4 — Right & Bottom-Right Edge Crowd `(855–885, 405–565)`:** Capillary `C-6` and bottom-right gear roots `M3_44..48` (`x≈858–865 mm`) crowd the right inner frame wall behind steel clips at `(880, 444)` and `(835, 548)`, with a flesh cap half-swallowing the corner gear at `(865, 535)`.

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
