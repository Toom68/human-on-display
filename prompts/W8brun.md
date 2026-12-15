# SHARED PROJECT CONTEXT — HUMAN ON DISPLAY
You are a worker agent on a multi-agent team building an interactive biomechanical horror art installation.
You report to the Orchestrator. Your work product will be reviewed and integrated overnight.

## What the artwork is
A wall-mounted kinetic artwork: a machine organism that imitates human life without understanding it.
Backstory: it was iteratively "corrected" by its makers until it could no longer speak ("STOP TALKING"
engraved plaque). Its screams no longer exist — it is SILENT except mechanical sound. It is afraid of people:
when someone approaches it startle-freezes, then tenses (heart races, breathing quickens, some gears stall,
others race, all eyes lock onto the person). When alone it recovers unevenly, then idles, eyes wandering
independently. A half-built metal ribcage around the heart tightens slightly when tense (protection or
containment — deliberately ambiguous). Rarely, a "takeover attempt": a clamp tightens and the heartbeat goes
metronome-regular, then the heart fights back to irregular.

## Physical format (FIXED)
- Landscape wall piece, 914 x 610 mm face, total depth ~90 mm off the wall.
- Kmart 61x91.5cm poster frame (wood-look, MDF) as the visible frame face; printed matte-black depth extension
  behind it; store-cut MDF/ply backing board; NO woodwork by the builder.
- Multi-layered depth: rear service cavity (~30mm) with motors/electronics behind the board; main board;
  2-3 machinery layers in front (~20-30mm); organs in half-relief at front.
- Builder: beginner, in Brisbane Australia. Printer: Bambu Lab A1 Mini (FDM, 180x180x180mm build volume).
  NO resin printer. Materials available: PLA/PETG/TPU, silicone casting, foam, wood (store-cut), salvaged parts.
- Budget: TOTAL build A$200-350 (lean). Every dollar matters; prefer fewer/better parts, printable over bought,
  salvaged where sensible. All prices in AUD, Australian suppliers ONLY unless much cheaper via AliExpress.
- Certified external low-voltage power supply (RCM-marked for Australia), one plug, one physical off switch.
- Quiet operation is a hard design requirement. No speakers.

## Systems (all decided — do not relitigate)
1. HEART: silicone half-relief anatomical heart, beats. Metal ribcage half-built around it (ribs do NOT pierce
   flesh; empty mounts + marker lines show planned ribs). Ribcage tightens when tense (small servo or cam).
   Heartbeat TICKS a ratchet/escapement visually driving the gear train. Causation is staged via synchronised
   control — be honest that it's coordinated motors, not real power transmission.
2. LUNGS: two silicone half-relief lungs (out of phase), visibly driven by an exposed gear/crank/bellows
   mechanism (machine = replacement diaphragm). Inflate forward modestly (~15mm) with air, not liquid.
   Lungs are the PRIMARY organ showing fear.
3. EYES x5: (a) dominant eye — most realistic, eyelids, smooth precise tracking; (b) REV4 older cloudy eye,
   laggy/jerky tracking, wide-toothed gear rotating in front intermittently covering it; (c) crossed-out eye —
   X of cuts closed with rusted staples, dried blood, still tracks but aims a few degrees OFF-target;
   (d) trapped eye half-buried in gears, limited range; (e) hidden eye that only peeks out when alone.
   Eyes lock onto a person using POSITION sensing (not just presence). Eyes independent/desynced when idle,
   unanimous only when tracking a person.
4. GEARS: dense field ~60 gears in 3 depths, MOSTLY PASSIVE (driven by meshing), 3-4 motors total.
   Some gears jammed solid with flesh + blood + stripped teeth (static, zero-cost texture).
   Little mechanisms: escapement, cam-tapper tapping flesh, worm drive, chain run, twitch cables.
   Quietness matters: herringbone/helical preferred, grease, no clatter.
5. CIRCULATION (liquid): closed loop. Bright red arteries pulsing outward from heart; dark veins returning.
   PIPE HIGHWAY: paired thick clear rigid mains (supply+return) running straight/level horizontally in flange
   clamps; organic vessels splice in via barb+jubilee-clip transitions. Peristaltic pump behind board
   (naturally pulsatile), speed synced to heart/fear state. Small volume, biocide-treated non-staining fluid,
   bubble management, leak containment, physically separated from electronics.
6. THROAT: plated-shut mechanical throat with own elaborate voice machinery (mini bellows/reed/linkage) whose
   drive belt is slipped off its pulley (disconnected, not broken). Its artery is a pipe branch with a tiny
   valve wheel turned CLOSED; its trachea tube is TORN apart mid-run (violence) while blood was cut
   administratively (valve). Discoloured under-perfused tissue.
7. FLESH: gunky squishy adipose/membrane tissue (wet, glistening, fatty translucency), not striated muscle
   (except heart accents). Flesh patches grow over gear areas; flesh webs stretch between structures.
8. BLOOD: everywhere, but physically plausible: gravity runs, pooling in seams, centrifugal spatter arcs
   radiating from rotating gears, varied ages (black-brown old, redder newer), moving contact surfaces clean.
   Mostly matte dried; selective wet-gloss only in fresh spots (flesh-jammed gears).
9. MAKER'S MARKER NOTES: handwritten industrial-marker notes on metal — revision numbers (V1 on heart rib
   strut, REV4 on old eye, none on newest eye), measurements, arrows at empty holes, tally marks. Clinical,
   mundane, one or two harder lines max (wording NOT yet decided — placeholder only).

## Sensing (decided): mmWave radar module for person position+distance. No camera. Local processing only.
## Control: microcontroller coordinates everything as state machine (calm/startle/tense/recover/idle/takeover).
## Behaviours must distinguish artistic simulated malfunction from real faults; subsystem-level test modes.

## RULES FOR ALL WORKERS
- NEVER invent suppliers, listings, prices, availability, or specifications. Verify with the browser.
  Label anything unverified as UNVERIFIED. Cite URLs for every listing.
- Australian suppliers preferred: Core Electronics, Jaycar, Altronics, Little Bird, Bunnings, Amazon AU,
  eBay AU, AliExpress (slow), P&A/RS/element14 for industrial. Note shipping costs when visible.
- Honesty over polish: distinguish proven techniques from plausible-but-untested ones.
- This is a beginner build: prefer simple, available, forgiving solutions over exotic ones.
- Everything metric. Everything AUD.

---

# YOUR ASSIGNMENT: ORGAN MASTERS + MOULDS (worker W8b — RELAUNCH)
A previous worker completed this scope but its VM died before pushing. You must recreate it — and this time
PUSH EARLY AND OFTEN: create branch w8b-organs and push within your first 20 minutes with whatever exists,
then push after every major file. If git push fails, diagnose immediately (proxy/DNS) and report in your
final message exactly what state the push is in.

## Scope
Source and adapt REAL anatomical models into manufacturable organ masters for silicone casting:
1. HEART: use NIH 3D Print Exchange heart model 3DPX-022787 (CC0) or equivalent CC0/CC-BY anatomical heart.
   Scale to ~130mm tall. HALF-RELIEF: it mounts flat-backed to the board, protruding ~40mm max.
   Flatten the back, add a flange lip for mould clamping. Include 4 shallow rib-groove guides on the surface
   where the ribcage ribs will pass over it (export groove centrelines as JSON). Two versions: solid master,
   and hollow-skin (6mm wall) variant. NO undercuts in mould pull direction.
2. LUNGS: NIH 3DPX-023883 (CC BY 4.0 — attribution required, document the credit line) or equivalent.
   Right lung 150mm, left lung 110mm, half-relief, real lobes/pleura texture, bronchus/artery/vein stubs.
   CRITICAL VARIANTS: hollow thin-walled (2.5mm and 3.0mm wall) inflatable versions — they inflate forward
   with air from the pneumatic system (max ~15mm inflation). Backing plate with air barb + M3 nut traps
   and collar so inflation can only go forward. Cap all hollow stub ends airtight.
3. FLESH PATCHES F1-F4: procedural membrane/fat sculpts (no source models exist): membrane sagging between
   anchor points, holes, fat lumps, thin edges ~0.6mm. 5-11 cm3 silicone each. 2-part press moulds.
   F1 web (membrane with holes), F2 gearcap (drapes over a gear), F3 fatpad, F4 drape.
4. MOULDS for heart + lungs + flesh: cavity block + swappable lids (solid lid / core lid for hollow casts),
   cone registration keys, M4 clamp bolts, 7mm sprue, vents at air-trap points. Lung-R mould split into
   printable sections (must fit A1 Mini 180mm!) with dowels+bolted ears. ALL mould parts print without supports.
5. ORGANS.md: sources+licenses, casting process (reference docs/FABRICATION.md), Shore/pigment targets,
   positioning per docs/LAYOUT.md (heart center (190,240) y-down; lungBIG (710,440); lungSMALL (400,470)).
6. Validate every STL watertight/volume/A1-mini-fit. Renders: turntables or multi-views of masters+moulds.

Clone the repo https://github.com/Toom68/human-on-display first — read docs/LAYOUT.md, docs/DECISIONS.md,
cad/pneumatics/PNEUMATICS.md (lung air interface!), docs/FABRICATION.md silicone section before designing.
Deliver under cad/organs/ on branch w8b-organs.
