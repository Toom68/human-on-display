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
| ribcage zone | 130-260 | 170-320 | backplate frame, ribs arch over heart, clearance 3-6mm |
| ratchet/escapement | 280 | 310 | ticked by heartbeat; first gear of train A |
| bellows unit | 554 | 280 | envelope ~152x150x28 actual W9 (shifted +14mm X per DECISIONS.md) |
| lung BIG | 710 | 440 | half-relief ~150mm, rotates slightly off vertical |
| lung SMALL | 400 | 470 | half-relief ~110mm, lying ~sideways |
| throat | 855 | 140 | exiled upper-right; voice machine beside it at (830-890, 230-300) |
| voice bellows+reed | 872 | 260 | compact 80x60x40, belt slipped off pulley |
| trachea path | bellows(570,370) → torn(760,230) → throat(830,185) | — | severed mid-run |
| plaque | 600-755 | 568-594 | silver, bottom right-center |

## Eyes
| eye | x | y | type |
|---|---|---|---|
| dominant | 370 | 140 | pan/tilt+lids, precise |
| REV4 | 795 | 330 | pan/tilt laggy + occluding gear in front |
| crossed-out | 110 | 470 | pan/tilt off-target |
| trapped | 505 | 250 | pan-only, inside gear cluster (fixed from 360 typo — clears pipe highway) |
| hidden | 440 | 330 | reveal mechanism, dark inlet cavity |

## Pipe highway (series loop)
- Supply main: rigid clear 12mm OD horizontal at y≈365, x from 70 to 865, P2 plane front.
- Return main: parallel at y≈391 (26mm dual-rail spacing per W11; darker fluid).
- Pump (rear cavity behind ~(150,460) lower-left wet zone with board slot): pump → heart visual feed → supply main →
  series detours: tee-flange (300,365) down to lung-small zone; tee-flange (520,365) to lung-big zone;
  throat branch valve at (770,365)→(770,300) CLOSED; end of supply main loops into return main at x≈865
  through heart-vessel visual; return main drains back to pump inlet.
- Junction flanges at (300,365), (520,365), (650,392), (430,392), valve at (770,300).

## Gear sub-trains (3 parallel, per W4 topology)
- TRAIN A "heart train": ratchet (280,310) → cluster around (190-330, 300-430) → extends to center.
  Driven by 28BYJ stepper. Tick-synced.
- TRAIN B "lung train": drive gear (300,180)r40 → (430,280)r30 → bellows crank. Driven by 37mm gearmotor.
- TRAIN C "field train": center-right dense coverage (480-700, 200-450) incl trapped-eye gear (505,250)r32
  and occluding-gear drive. Driven by GA12-N20.
- TRAIN D "rogue slow": sparse upper gears (60-900, 60-180) slow independent. GA12-N20.
- Static jammed gears at (260,390)r30 and (700,210)r26 (+ flesh, blood). Static fillers elsewhere.

## Flesh patches
| patch | zone | notes |
|---|---|---|
| P-a | (330-450, 60-160) top-center | membrane web w/ holes |
| P-b | (600-700, 440-545) lower-right | over gears near lung big |
| P-c | (70-180, 510-595) bottom-left corner | spills toward frame edge |
| P-d | webs heart→ratchet→gears | thin veins+membrane strands |

## Little mechanisms
escapement (330,230) | cam-tapper (655,500) tapping flesh P-b | worm drive vertical (60,300) |
chain run (660-810,556-570) | twitch cable (480,300)→flesh P-a edge

## Dark inlets (cavities between layer plates, dim backlight optional)
(440,330)r~70 hidden eye | (880,300) throat depths | (490,120) top-center | (200,540) bottom-left

## Marker notes
"drill 4mm x2 →" at (130,160) heart area | "|||| |||" at (470,420) | "v2?" at (230,540) |
"V1" on rib strut | "REV 4" at (770,355) near eye | plaque STOP TALKING

## Rear cavity placement (behind board, z negative)
MCU+PCA9685 tray (767,120) | PSU entry+kill switch bottom-right corner | pump (150,460) lower-left w/ board slot |
motor mounts per train: stepper (280,310), 37mm (300,180), N20 (560,300), N20 (480,100) |
cable raceways along bottom edge + right edge. Radar module behind board front-facing at (457,580)
center-bottom (must see through front opening — check material transparency!)
