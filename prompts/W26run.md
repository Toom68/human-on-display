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

# YOUR ASSIGNMENT: ART-DIRECTION IMPLEMENTATION (worker W26) — owns docs/FABRICATION.md, docs/LAYOUT.md,
assets/, composition docs, BOM/marketing-level docs. Branch w26-art-direction. Push early/often.
Read REVIEW_R2.md FULLY - it is your spec. Also docs/DECISIONS.md.

## Implement these review directives into the project docs (edit files, don't just comment)
1. FABRICATION.md corrections: fix Tamiya X-27 chemistry error (use X-19/X-1 or alcohol ink, never water
   acrylic in solvent acrylic); cut blood coverage ~65% - rewrite blood map to 4-5 focal zones (jammed gears,
   stapled eye slit, selective throat) with everything else as machine oil/rust/amber serous seepage; upgrade
   pigments to PV19 alizarin + PBr7; add mould-smoothing as MANDATORY for hero organs (primer-filler+wet sand
   +sealer or clay-over-core); replace foil-crease flesh method with sponge-stipple + fascia strand technique;
   anti-dust strategy for silicone (matte powder except recessed wet accents).
2. EYE REALISM: rewrite FABRICATION.md eye section - dominant+crossed use real 24mm acrylic reborn doll eyes;
   REV4/trapped/hidden use commercial photo-lab macro iris prints (write the exact prep instructions);
   add 'bury every square faceplate' socket-dressing procedures (silicone flesh collars, metal apertures);
   crossed-out eye becomes X-stapled silicone shroud procedure. Add reborn eyes to BOM (already in research).
3. PLAQUE: redesign in docs - small tarnished stamped industrial equipment tag (60-80mm), mounted near throat
   or frame rebate, discovered-not-announced. Update LAYOUT.md plaque entry. Marker notes: cut to 3-4 clinical
   marks only (V1, REV 4, one dimension, CLOSED at valve) - delete tallies/v2?/hard-line everywhere they appear
   (FABRICATION, LAYOUT, DESIGN_PROPOSAL references).
4. LAYOUT.md composition upgrades: orphan static gears must belong - rewrite their entries as half-buried
   under sheet-metal cover plates or crushed in flesh; add 2-3 dark steel cover plates with inspection cutouts
   as designed elements (positions+shapes described for fabrication); pipe highway partially swallowed by
   flesh/cover plate at 1-2 crossing points; bellows recessed behind dark cutaway plate.
5. REAL METAL LIST: add to research/mechanical.md BOM or new docs/REAL_MATERIALS.md - bent 4-6mm steel rod
   ribcage rods (replacing printed ribs - note the pivot/mechanism CAD stays), real rubber O-ring belt for
   throat (delete rigid printed belt - edit PNEUMATICS.md note), real steel chain, stainless jubilees,
   blackened socket-head fasteners, 2-3 salvaged sheet-metal plates. Costed AU items where possible.
6. EYE COUNT: implement cut of the TRAPPED eye as the new default (user originally wanted 3-4; reviewer
   confirms) - update LAYOUT.md, DESIGN_PROPOSAL refs, firmware config note (W25 keeps code, config disables).
   Document as 'recommended default, user confirms in morning'.
7. Write docs/ART_DIRECTION.md summarizing the restraint philosophy + before/after directives, so future
   contributors don't regress into maximalism.
End report: list of edits with reasons.
