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

## Pipe highway (series loop — W29 integrated vascular system, NOT two bars cutting the canvas)
- Supply main: rigid clear 12mm OD horizontal at y≈365, x from 70 to 865, P2 plane front (lightly frosted near clamps with 0000 steel wool + grime to break gaming-PC gloss).
- Return main: parallel at y≈391 (26mm dual-rail spacing per W11; **smoked/dark-tinted** sleeve or darker return tube to differentiate from supply).
- **Interrupted routing — 4 dives behind cover plates & flesh (re-emerging, never continuous-visible):**
  1. `x ≈ 68–138`: both mains dive behind **`CP-1`** lower lip & left-edge flesh compression collar (pinning tubing under steel plate).
  2. `x ≈ 235–290`: **`P-d`** flesh web + fascia bridge grows directly OVER both mains (`STATIC_01` crushed beneath).
  3. `x ≈ 548–625`: **`CP-2`** stepped cutaway steel shroud bridges/swallows both bare mains (notched clear of `(520, 365)` junction block).
  4. `x ≈ 745–815`: **`CP-3`** lower steel flange + right-side flesh tendon swallows both mains before they re-emerge into the right-end U-turn bend at `x ≈ 865`.
- **Visible branch events (W11 junction tees + stainless jubilee clips + aged brass barbs):**
  - Heart feed/return: `(155, 365)` + `(190, 391)` via pulse bulb into heart base splices.
  - Small Lung detour: tee-flange `(300, 365)` → `(400, 470)` → return `(430, 391)`.
  - Big Lung detour: tee-flange `(520, 365)` → `(710, 440)` → return `(650, 391)`.
  - Upper-center vascular feed: branch off `(450, 365)` climbing behind `CP-2` toward Dominant Eye `(370, 140)` & `P-a`.
  - Lower-left flesh/machine branch: branch off `(175, 391)` → **W29 Inline Needle Valve `(225, 542)`** → `P-c` & Crossed-Out Eye collar.
  - Throat valve branch: `(715, 290)` turned **CLOSED** (prop stub; never restrict live series loop).
  - Lower-right flesh/machine branch: `(770, 391)` → `P-b` / cam-tapper / bottom-right return.
- **4 mm silicone capillary vessel network (W29):** thin 4 mm ID / 6 mm OD clear silicone capillary runs (filled with aged dark red/venous fluid or tinted static visual loops) web outward from the mains and organ bases across the **entire board**:
  - **Bottom-edge return arc:** runs along `y ≈ 550–590` from `P-c` `(80, 565)` → needle valve `(225, 542)` → under small lung `(370, 555)` → skirting above/around radar keep-out `(457, 580)` → tumbling counter `(588, 542)` → `P-b` `(680, 535)` → bottom-right corner `(845, 565)` → rising into return main `(865, 391)`.
  - **Left-edge ascending capillaries:** hug `x ≈ 30–65` from `P-c` `(65, 540)` behind `CP-1` up past ribcage spine `(35, 240)` into upper-left worm cluster `(75, 110)` & `P-e`.
  - **Top-edge capillary arc:** arches across `y ≈ 40–95` from `P-e` `(120, 65)` → above heart `(230, 85)` → `P-a` / Dominant Eye `(370, 75)` → under/around flywheel `(555, 85)` → top-right M3 gears `(740, 75)` → severed throat stub `(845, 145)`.
- Pump (rear cavity behind `(150, 460)` lower-left wet zone with board slot). Real stainless jubilee clips + brass barbs + blackened socket screws (`docs/REAL_MATERIALS.md`).

## Gear sub-trains (W29 Compression Pass: 113 gears, 92 verified meshes) & Static Fossil Rule
- **TRAIN M1 "heart + bottom-left/center root"** (34 gears): big drive `(308, 195)` m=2.5 Z=32 + upper-left root reaching `y≈45` + **Plane 0 south root diving behind Pipe Highway** into bottom-left (`x=50..290, y=350..565`) and bottom-center (`x=290..440, y=490..565`, clear of radar `(457, 580)`). Driven by 28BYJ-48 stepper + slip clutch.
- **TRAIN M2 "upper-center + flywheel root"** (23 gears): trapped-eye ring `(505, 250)` → upper-center root reaching `y≈36–65` across `x=425..620` + coaxial **Ø62 mm Spoked Flywheel `(554.7, 84.7)`** on Plane 2. Driven by 28BYJ-48 stepper.
- **TRAIN M3 "right + lower-center/right root"** (36 gears): REV4 occluder `(795, 330)` → upper-right root reaching `y≈55` & crowding throat + Plane 0 south root driving **Cam-Tapper `(663.2, 488.6)`**, **3-Digit Tumbling Counter `(588.5, 542.5)`**, and bottom-right corner root reaching `x≈885, y≈565`. Driven by 28BYJ-48 stepper.
- **TRAIN M4 "top-left worm root"** (11 gears): 20:1 worm drive `(75, 110)` extending into top-left corner `(45, 55)` and eastward along top edge `(x=100..260, y=40..105)` on Planes 0 & 1. Driven by 28BYJ-48 stepper.
- **Static & jammed fossils (ZERO floating orphan gears):**
  - `STATIC_01_jammed_flesh (255, 395)`: crushed in `P-d` flesh web swallowing Pipe Highway, 3 stripped teeth + surgical focal blood.
  - `STATIC_02_jammed_right (664, 234)`: flesh-jammed beside M3, 3 stripped teeth + surgical focal blood.
  - `STATIC_03_fossil_bl (68, 558)`: crushed inside `P-c` bottom-left flesh spill pressing against left/bottom frame rebate, 3 stripped teeth.
  - `STATIC_04_fossil_cp1 (62, 345)`: stalled broken-train fossil half-buried under `CP-1` left edge, 3 stripped teeth.

## Flesh patches (W29 Compression Spread — sponge-stippled + pulled fascia strands; matte powdered except recessed wet crevices)
| patch | zone | notes |
|---|---|---|
| **P-a** | `(310–470, 35–165)` top-center | extended membrane web w/ holes pressing toward top frame edge; surrounds Dominant Eye collar |
| **P-b** | `(590–725, 435–565)` lower-right | over gears near lung big; tapped by cam-tapper `(663, 489)`; tendons reach toward chain & bottom-right edge |
| **P-c** | `(15–220, 480–605)` bottom-left corner | **extended corner spill** merging with Crossed-Out Eye X-stapled shroud; crushes `STATIC_03_fossil_bl`; presses hard against left & bottom inner frame walls |
| **P-d** | `(220–315, 290–420)` heart→ratchet→pipes | thin veins + fascia strands swallowing both Pipe Highway mains over `STATIC_01` |
| **P-e** | `(20–150, 20–160)` top-left corner *(W29)* | thin translucent fascia web bridging M4 worm drive & ribcage top corner, pressing against top-left frame rebate |
| **P-f** | `(285–525, 495–595)` bottom-center *(W29)* | vascular membrane web bridging small lung & lower M1/M3 gears, notched clear of Rd-03D radar window `(457, 580)` |

## Little mechanisms (W5 + W29 complete set)
escapement `(280, 310)` | cam-tapper `(663.2, 488.6)` tapping flesh P-b | worm drive `(47.9, 110.0)` |
**real steel jack/roller chain run** `(665–801, 542–552, docs/REAL_MATERIALS.md)` | twitch cable `(480, 300)`→flesh P-a edge |
**W29 upper-zone spoked flywheel** `(554.7, 84.7)` (Ø62 mm, Plane 2 on M2) |
**W29 inline capillary needle valve** `(225.0, 542.0)` (Plane 2, lower-left capillary branch) |
**W29 3-digit mechanical tumbling counter** `(588.5, 542.5)` (Plane 2, pawl-indexed off M3)

## Frame Pressure Points (W29 Compression Thesis — the body does NOT fit)
At 4 deliberate perimeter points, machinery, flesh, and tubing press directly against or crowd the inner matte-black frame rebate (`15 mm` inner wall) so the frame reads as **containment**, not display:
1. **FP-1 — Bottom-Left Corner `(15–130, 510–605)`:** `P-c` adipose/membrane spill, crushed gear `STATIC_03_fossil_bl`, and 4 mm capillary loop physically bulge against the left and bottom inner frame walls.
2. **FP-2 — Left Mid-Edge `(15–75, 175–385)`:** W15 ribcage spine (`x=26`), `CP-1` patinated steel plate + half-buried `STATIC_04_fossil_cp1`, and left-edge ascending capillaries pinned under steel against the left frame wall.
3. **FP-3 — Top Edge `(320–610, 15–85)`:** `P-a` membrane tendons, top-row M1/M2 gears (`y≈36–45`), and the Ø62 mm spoked flywheel `(554.7, 84.7)` crowd the upper frame rebate.
4. **FP-4 — Right Edge `(840–905, 115–565)`:** Exiled throat (`855, 140`), W9 voice rig (`872..914`), Pipe Highway 180° U-turn (`865`), and lower-right gear `M3_36_lr_frame_e` (`x≈865`) strain against the right frame wall.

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
