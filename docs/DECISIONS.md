# ENGINEERING DECISION LOG — locked unless noted
Updated continuously by the Orchestrator as research lands.

## From W4 mechanical research (2026-12-16)
- CAD toolchain: OpenSCAD (dev snapshot, Manifold backend) + BOSL2 gears.scad for gear generation.
- Gear topology: NOT one serial 60-gear chain (friction stalls it). 3 parallel branched sub-trains,
  max 5-8 mesh hops per motor, ~12-15 driven gears/motor + 15-20 static flesh-jammed gears.
- Gears: module 1.5-2.0 herringbone for runners, 0.15mm backlash allowance, PTFE synthetic grease.
- Centre distances locked by PRINTED bearing-carrier plates (A1 Mini XY precision), not hand-drilled board.
- Motors: 3-4x 28BYJ-48 5V steppers (quiet, cheap, long-life) for gear trains + heart escapement;
  1x 12V 37mm gearmotor under-volted for lung crank (higher torque).
- Budget reality: full retail mechanical BOM A$438 over envelope; lean path A$195-245. USE LEAN PATH.

## From W3 materials research (2026-12-16)
- Lean materials+fx total ~A$174 (ex-shipping). Eyes: print iris photo + 25mm glass cabochon dome
  (cheap, hyperrealistic) rather than buying prosthetics. Verify compatibility with W7 eyeball geometry (24mm).
- Permanent blood: dual-surface system (see report) — kitchen syrup recipes fail permanently (mould/bugs).
- Rust: real chemical rust on zinc-stripped staples (~$13); rust-effect paint for printed brackets.
- Frame: gel stain evidence on foil-wrap is mixed — test first; fallback matte black.
- Silicone: products/shore per organ in report; silicone-on-silicone bonding required for paint durability.

## Pending: W1 electronics, W2 fluids (running)
## Cross-worker coordination notes
- W5 gears must follow the 3-sub-train topology + module/backlash decisions above (was launched pre-research
  with correct-but-generic guidance; review at integration, adjust if conflicting).
- W7 eye modules: eyeball shell must fit 25mm cabochon iris dome process from W3.

## From W1 electronics research (2026-12-16)
- Radar: Ai-Thinker Rd-03D (Core Electronics A$17.25) primary; HLK-LD2450 fallback. NOTE: W10 firmware was
  launched assuming LD2450-style protocol — integration must confirm Rd-03D protocol support or adjust.
- MCU: Raspberry Pi Pico 2 WH (RP2350) primary. PCA9685 servo rails. Feetech FS90MG x13 + MG996R x1 ribcage.
- Power: 12V main rail, bucks to 6V servos/5V logic; Mean Well GST60A12 60W certified PSU A$46.
  Rocker kill switch + fuse.

## ORCHESTRATOR RESOLUTION: motors (W1 vs W4 conflict)
W1 recommended GA12-N20 DC gearmotors; W4 recommended 28BYJ-48 steppers. RESOLVED:
- Continuous gear sub-trains: GA12-N20 12V DC gearmotors (smoother continuous motion, cheap) x2-3.
- Heart escapement TICK: 28BYJ-48 stepper x1 (precise single-step-per-beat, holds position quietly).
- Lung crank: 12V 37mm gearmotor under-volted (torque) — W4 stands.
## ORCHESTRATOR RESOLUTION: fluids design (from W2)
- Series loop ONLY (parallel branches starve). No tees feeding parallel organs.
- Pump does not fit 30mm cavity → backing board gets a slot cutout OR local cavity bump-out behind pump zone.
  W6 structure must accommodate (integration note).
- Fluid: Thermaltake T1000 red coolant PG-based; NO non-staining fluid exists → leak containment is the strategy.
## BUDGET CRISIS (flagged for user morning brief)
Lean totals: materials+fx ~$174 + mechanical lean ~$195-245 + fluids lean ~$159-251 + electronics TBD +
frame/board ~$40 → realistic full-build total ~$600-800, NOT $350. Options to present to user:
(a) expand budget, (b) defer liquid loop to a later phase (pipe-highway-ready design), (c) trim organ realism,
(d) phased spending. Phase 0 study piece unaffected (~A$50).

## INTEGRATION DECISIONS — overnight wave 2 completions (2026-12-16 ~02:15)
- RADAR: firmware written for HLK-LD2450 (full parser implemented, proven in HA community). W1 research
  preferred Rd-03D; both 24GHz UART mmWave. DECISION: LD2450 is primary now (working parser wins), Rd-03D
  remains documented alternative. Cost delta trivial (~A$2.74).
- MCU: firmware is Arduino-ESP32 C++17 with HAL abstraction. DECISION: ESP32-S3-DevKitC-1 (~A$20) replaces
  Pico 2 WH as primary MCU. Pin mapping must be reconciled with research/electronics.md wiring architecture
  (PCA9685/I2C, TB6612, ADC rails identical electrically). Fixer-pass task.
- BELLOWS position final: (554,280) per W9 interference resolution vs crank gear at (430,330).
- All worker "UNTESTED physically" caveats stand: nothing is print-validated yet. Phase 0 study piece exists
  precisely to buy down these risks cheaply.
- PRINT TIME REALITY (W12): full build = ~199h print time over 35 plates, 2.4kg filament (5 spools: 2 PLA,
  2 PETG, 1 TPU). This is 2-3 weeks of evenings/overnights printing, not a weekend. Morning brief item.
- GRAPHITE POWDER CONFLICT (W17 catch): materials.md recommends graphite gunmetal finish on gears,
  mechanical.md warns conductive dry graphite dust harms motors/paint. DECISION: graphite ONLY as sealed
  surface finish on static/jammed gears, never on moving mesh surfaces or near electronics; moving gears
  use paint-based metalisation.
- Phase 0 verified spend: A$53.54 core (IKEA FISKBO frame path) — matches envelope.
- 28BYJ-48 vs GA12-N20 motors: both used - 28BYJ for light trains/escapement, N20 or 37mm for power trains.
  Not a conflict, a division of labour. Documented in W5's motor assignments.
- COMMUNITY VALIDATION (W22) adopted changes: commercial aluminium french cleat replaces printed primary
  cleat (layer-tension failure risk); MOSFET servo-rail kill switch added to electronics BOM; continuous
  light gear trains move from brushed N20 to 28BYJ-48 steppers (brush-life 200-500h unacceptable for
  months-long display); bellows becomes quick-swap cartridge + spares design; radar gets foil shield +
  vibration isolation + ghost filtering; PharMed BPT pump tube; PV19 permanent alizarin for blood.
  N20s may still power intermittent/stall-tolerant duties. BOM costs adjust slightly up (+A$20-40) - worth it.

## COMPRESSION THESIS — user directive 2026-12-16 08:20 (supersedes negative-space minimalism)
User: "its supposed to be as if a horrible person shoved a human being into a photo frame. not just framing
the machine. the entire frame should be covered in machinery and gears as humans are too big to shove into a frame"
DENSITY = COMPRESSION. The frame CONTAINS the organism. Coverage must reach all edges; things press against
the frame. ART_DIRECTION restraint rules still apply to blood/literalism/materials — density comes from
system reach (meshed trains, vessel networks, flesh spread), never floating decoration.
Also user directives same session: pipes must feel CONNECTED (branch/dive/web, not bars across); total printed
mass target < 3kg (from 5.7kg) via shell moulds, sparse thin plates, elimination of hidden tiles.
- FLESH INTEGRATION checkpoint (user note 2026-12-16): flesh must bridge/wrap/connect into machinery
  (membrane webs, strands into mechanism gaps, growth over pipes), never read as disconnected islands.
  Verify in W29 compression re-render; physical build reinforces via fascia-strand fabrication techniques.
- DEFECT + REVIEW GATE (user 2026-12-16): trachea render geometry is a straight diagonal sweep that clips
  through gears/valve — reads as accident. Physical trachea must be a ROUTED path: bent around machinery,
  clipped to standoffs, diving behind plates. When W29 compression render lands, verify trachea routing;
  if still clipping, run targeted routing fix (waypoint path + clips in LAYOUT, routed curve in render script).
- 2026-12-16 10:30 consolidation complete: W29 advanced line merged (140 gears, 2.88kg), trachea dive-routing fixed
  + rendered, W31 booklet sync merged + eye positions corrected to canonical, W30 study edition merged (15 gears,
  vessels, fossils; A$53.54 Tier-1 preserved; PR#11 review-passed). Final v4 renders in renders/. Export zip refreshed.
