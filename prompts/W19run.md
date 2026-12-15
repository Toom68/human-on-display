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

# YOUR ASSIGNMENT: FABRICATION & FINISHING MANUAL (worker W19)
You are the practical-effects fabrication lead. Produce docs/FABRICATION.md — the complete art-finishing
manual that turns printed plastic into wet, rusted, flesh-gunked horror. This document is the difference
between tacky halloween prop and convincing art. Pull research/materials.md as your primary source; also read
docs/DESIGN_PROPOSAL.md, cad/gears/GEARMAP.md §6 (blood rules), docs/LAYOUT.md.

Write detailed step-by-step procedures (with safety notes, timing, failure modes) for:
1. SILICONE ORGAN CASTING: Ecoflex 00-30 pigmentation (flesh adipose look — yellowish translucent gunk, NOT
   clean muscle), mould prep from printed masters, degassing-free technique for small parts, demoulding,
   seaming. Heart-specific treatment (more muscular, deeper reds). Eyelid skin membranes.
2. BLOOD SYSTEM: the physics rules — gravity runs, centrifugal spatter arcs radiating from rotating gears,
   age variation (black-brown cracked old vs fresher red), contact surfaces clean. Exact recipes from
   materials research (Tamiya X-27 wet blood, oil-paint+silicone flexible blood, acrylic matte dried blood).
   Application order and maps: WHERE on the actual board layout (jam sites, staples, throat, pool points).
3. RUST & METAL WEATHERING: printed gear metalisation (graphite gunmetal), rust on steel staples/brackets
   (vinegar+peroxide process), grime in recesses, wear polish on meshing surfaces.
4. FLESH PATCHES: sculpting membrane/adipose over jammed gears, bridging tooth-to-tooth, wet gloss sealing.
5. FRAME FINISHING: gel-stain on foil-MDF Kmart frame (scuff/wipe/seal), aging the frame edges, maker-notes
   marker tests before clear coat.
6. EYES: iris print mounting behind cabochon, corneal bulge clear coat, sclera tinting/bloodshot detail,
   eyelid skin fitting over printed lids, clouding the REV4 eye.
7. FINAL ASSEMBLY SURFACE PASS: integrating organs into machinery (transition zones flesh-to-metal),
   tube wetness, final grime pass, what NOT to touch (moving surfaces, radar window area).
8. Maker-notes placement guide: clinical/mundane revision markers, positions per layout, style rules.
Format: numbered steps, ingredient quantities, dry/cure times, explicit "test first" gates, and a
hierarchical shopping/usage list referencing research BOM line items. Be concrete, not vibes.
