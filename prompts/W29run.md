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

# YOUR ASSIGNMENT: THE COMPRESSION PASS — density iteration + re-render (worker W29)
THE USER HAS SPOKEN. His exact words: "its supposed to be as if a horrible person shoved a human being into
a photo frame. not just framing the machine. the entire frame should be covered in machinery and gears as
humans are too big to shove into a frame."

This is the defining artistic thesis: DENSITY = COMPRESSION. A whole body crammed into 914x610mm. The frame
CONTAINS the organism; it does not display it. The current renders fail: blank zones at top edge, bottom edge,
left edge read as unfinished. Nothing in a compressed body has margins.

## Your job (branch w29-compression, push early/often)
1. READ FIRST: docs/ART_DIRECTION.md (restraint rules still apply — density is compression, NOT maximalist
   clutter or more blood), docs/LAYOUT.md, docs/integration_positions.json, cad/gears/GEARMAP.md,
   renders/RENDERS.md and the v2 renders (renders/hero/02_hero_front_moody.png — study its empty zones).
2. EXTEND THE GEAR FIELD into the empty zones — top edge band, bottom edge band, left edge. Rules that keep
   it art not clutter: every new gear must MESH into an existing train (extend the trains outward like roots)
   or be a static jammed fossil visibly belonging to a broken train or crushed in flesh. Use the existing
   parametric generator (cad/gears/gears_gen.py + layout_engine.py) — add gears, rerun mesh verification
   (must PASS), regenerate STLs. Target: gear coverage reaching within ~40-70mm of every frame edge somewhere
   in each quadrant, layered depth overlapping. Thin vessels (silicone capillary runs), flesh membranes and
   grime bridge the rest.
3. ADD THE MISSING LITTLE MECHANISMS to empty zones per original design intent: flywheel upper zone, needle
   valve, tumbling counter — printable, meshing or driven where sensible, documented in GEARMAP.
4. VESSEL NETWORK: design the thin-vein/capillary layout (4mm silicone tubing runs) that webs organs to the
   pipe mains across the whole board incl bottom edge returns — document paths in LAYOUT/hydraulics notes
   (no CAD needed beyond existing barbs; but DO update renders to show them).
5. FLESH SPREAD: extend flesh patch zones per LAYOUT (P-c bottom-left corner spill, P-d webs heart→ratchet,
   new membrane webs bridging gear clusters) — update positions doc. Compression detail: flesh pressed
   AGAINST the frame edges, gears half-swallowed, tubing pinned under plates.
6. FRAME PRESSURE: at 2-4 points, machinery/flesh/tubing should visually press against or crowd the inner
   frame edge — the body doesn't fit. Document these as design elements.

6b. PIPE INTEGRATION (user directive): "the pipes just cut along the artpiece, i want it to feel like its
   connected". The highway must stop reading as two bars crossing a painting. Fix in layout+renders+hydraulics
   docs: (a) branch events — visible artery tees diverting off the mains into the heart, both lungs, and 2-3
   flesh/machine zones (use existing W11 junction hardware); (b) pipes dive BEHIND cover plates/flesh at 3-4
   points and re-emerge — interrupted, not continuous-visible; (c) thin capillary vessels (4mm silicone)
   webbing outward from mains into organs across the whole board — the circulation must read as a SYSTEM of
   the body, not plumbing on top of it; (d) flesh/membrane growing OVER pipe sections at 1-2 compression
   points. Keep the industrial flange/clamp language (the contrast is wanted) but integrate endpoints.
6c. LIGHTWEIGHTING (user directive): total printed mass 5.7kg is too heavy — target under 3kg. Analyze the mass
   budget (print/inventory.csv) and cut it: (a) organ mould blocks → shell design, 3 walls, 10% or lightning
   infill — they are short-use casting tools, document in PRINTING.md; (b) 48 layer-plate tiles → 1.6-2mm
   shells at 10-15% gyroid, and eliminate tiles fully hidden beneath dense machinery (document which);
   (c) gears already thin — add lightening spoke cutouts to the big anchors if missing; (d) frame/structural/
   bearing/motor parts keep needed strength (document which parts MUST stay strong). Update print pipeline
   per-part settings inventory with mass estimates per part; produce a weight budget table per subsystem in
   PRINTING.md. Verify total projected printed mass under 3kg.
7. RE-RENDER using the W18b pipeline (renders/scripts): full hero set + closeups + lighting study with all
   additions. Materials per ART_DIRECTION (it is still law: real-metal look, restrained focal blood, no
   orphan decorations, buried faceplates). The difference: COVERAGE.
8. Update docs/LAYOUT.md + integration_positions.json + print pipeline inputs for added parts.
Success test: in the new hero render, every edge zone has machinery/vessels/flesh reaching it; nothing floats;
it reads as a compressed organism straining against its frame — not a tidy display.
