# HUMAN ON DISPLAY — project notes

Source brief: /home/thomas/Downloads/masterprompt.md (treat as inspiration, not spec).

## Corrections to the brief
- User is in **Brisbane, Australia**, NOT Singapore (brief is wrong). Use **AUD**, Australian suppliers,
  230-240 V / Type I plugs, RCM-marked power supplies. Initial budget ~A$50 (confirm).

## Phase
- Exploratory creative discussion. No production CAD, part selection, purchases or manufacturing
  until user explicitly approves a design direction.

## Direction so far (not final)
- Story: someone told the machine "STOP TALKING"; it was iterated until it could no longer speak.
- No screaming/loud audio (user wants it livable / showable). Voice survives only as a silent
  straining throat/sealed mouth when tense. Traces of past iterations (capped mouths, REV stamps) on board.
- Behaviour loop: person approaches -> startle freeze -> tense (faster breathing/heartbeat, some gears
  stop, others race, eyes lock on) -> person leaves -> uneven recovery -> idle (eyes wander independently).
  Proximity-scaled tension, slow habituation, needs position sensing (radar or local camera, no recording).
- Quietness is a design requirement. Liquids likely dropped.
- Goal: built for user's room first, to exhibition standard (modular, single certified PSU, off switch);
  exhibiting later is realistic, donation unlikely.
- A4 frame = possible small study piece first.
- Eyes: 3-4, scattered, avoid pairs that read as a face. Proposal: each eye is a different "revision"
  (smooth precise new eye w/ lids, older laggy/jerky eye, limited-range eye half-buried in gears,
  hidden eye that only peeks out when alone). Not all need 2 servos.
- MUST HAVE: one eye with a cut across the entire eye (user requirement).
  DECIDED: two cuts crossing in an X, closed with staples; staples rusted with old dried blood at punctures.
  Reads as "crossed out" (rejected revision). Proposal: it is the
  older eye, kept after being replaced; still tracks but aims slightly off-target.
- DECIDED: lungs are the primary organ (show fear/tension). Heart must be present, secondary.
  Lungs visibly driven by an exposed gear mechanism (machine = replacement diaphragm), but rhythm is
  self-controlled: gears hesitate, stall, hitch, speed up with tension. Two lungs may be out of phase.
- DECIDED dependency chain: HEART -> MACHINE -> LUNGS, and the machine is partway through CLAIMING the heart.
  Ideas: heartbeat ticks a ratchet/escapement so gears near heart pulse per beat, smoothing further away;
  fear propagates visibly with delays (heart, then gears, then lungs); heart partially encased (half-built
  cage, bolts/brackets in tissue, vessels turning into pipes); rare "takeover attempts" where a clamp squeezes
  and heart rhythm goes metronomic, then heart fights back to irregular. Causation is simulated via
  synchronised motors (be honest about this). Possible: takeover frequency slowly increases with uptime.
- REVISED claiming stage (user 2026-12-15): NOT brackets bolted INTO the heart. The machine is building a
  RIBCAGE-like protective structure AROUND the heart - copying human anatomy it doesn't understand (heart
  belongs in a ribcage). Same "early/half-finished" stage: a few curved metal ribs present, more planned
  (empty mounts, marker lines). KEY AMBIGUITY: ribcage or cage? protection or containment? unresolved on purpose.
  No bolts pierce tissue anymore. V1 marker note moves onto a rib strut. Takeover-attempt behaviour TBD
  (does the cage tighten when tense?)
- CONFIRMED: maker's handwritten marker notes on the piece: revision notes (e.g. "V1" on heart bracket,
  REV numbers on older eyes, none on newest eye) and creation/installation notes (measurements, arrows at
  empty bolt holes, tallies). Same hand as surgical-marker lines on heart.
  NOT confirmed: any specific lines/wording (e.g. "stop looking at me", "STOP LOOKING", "discontinued -
  kept looking" are only candidates). Guidance: mostly clinical/mundane, at most 1-2 harder lines.
  Use industrial/paint marker, test before clear coat, age with grime.

- DECIDED housing: multi-layered FLAT BOARD style. Visible depth via stacked layers/cutouts, but total
  protrusion close to a traditional (deep) picture frame. Depth is the key engineering constraint:
  organs in half-relief, lungs inflate modestly forward, bellows lies flat or hides behind, motors/servos/
  electronics in a slim rear service cavity with linkages through the board. Sketches A-C superseded.
- DECIDED max size: 24 x 36 in (610 x 914 mm), assume portrait. NO woodwork / custom-built wooden frame.
  Depth can grow a bit if that does not require woodwork. Backing panel can be cut to size by the store.
- DECIDED frame look: traditional dark wood frame preferred; plain black acceptable fallback. No glass.
- Rough composition sketches (layout only): concepts/sketches/ (A flat board, B shallow cabinet, C grows from wall).
  Regenerate: cd concepts/sketches && python3 make_sketches.py && rsvg-convert -w 1500 X.svg -o X.png

## Open questions
- Eye mix: proposed revision-differentiated eyes (see Direction).
- Lung drive mechanism: bellows-inflated vs mechanical ribs vs hybrid.
- DECIDED frame: Kmart "Large Poster Frame 61cm x 91.5cm, Wood" A$20 (exact 24x36in), verified listing
  kmart.com.au/product/large-poster-frame-61cm-x-91.5cm-wood-42376491 - BUT it is foil/paper-wrapped MDF
  with perspex, NOT real timber (white sibling listing states MDF; reviews confirm oak-look is not real wood).
  Regular stain/oil will NOT soak in. Darkening requires GEL STAIN or glaze (sits on top, works on non-porous;
  technique used on laminate/fibreglass). Test first; may need light scuff-sand + bonding. Fallback: black version
  of same frame. Perspex discarded. Frame depth only ~15mm; printed extension behind as planned.
  NOTE: A$20 frame = 40% of initial A$50 phase budget. USER: will expand budget for the frame if needed.
  Composition discussion began 2026-12-15; portrait assumed, confirm.
- Final depth (~70-90 mm proposed; user open to deeper if no woodwork).
- Liquid system spec: fluid type, tube materials, pump, fill/drain, leak containment.
- Placement in room / what the room is used for (habituation, sleep mode).
- DECIDED (user 2026-12-15): DENSITY. Full-coverage gear field in multiple depths + many extra little
  mechanisms (escapements, cam-tappers, worm drives, chains, twitch cables). Flesh patches grow over the field.
  LIQUID IS BACK IN: semi-translucent arteries/veins with visible pulsing. Key ideas: peristaltic pump
  (naturally pulsatile, hidden behind board), pump speed synced to heart/fear state, small volume closed loop,
  barbed+clamped joints, drip containment, physically isolated from electronics, biocide-treated fluid.
  Mechanism economics: most gears PASSIVE, driven by meshing - 3-4 motors can animate dozens of gears.
  D3 sketch = current leading composition direction (dense field). Light-pulse tubes idea dropped in favour of real liquid.
- DECIDED (user): some gears are FAKE/static - jammed solid with flesh grown into the teeth, coated in blood.
  Cost-free texture; moving gears nearby for contrast; jammed gear may have stripped/broken teeth where the
  train forced it before dying.
- DECIDED (user): the whole piece is heavily bloodied. Execution guidance: blood must TELL STORIES - gravity
  runs, pooling in seams/undersides, centrifugal spatter arcs flung from rotating gears onto surroundings,
  varied ages (black-brown old vs redder newer), wiped/handled spots cleaner. Keep moving contact surfaces
  clean (meshing teeth, bearing seats). Mostly matte dried look; selective wet-gloss only where "fresh".
- DECIDED (user, ask_user_question): depth ~90mm total off wall. Sensing: mmWave radar module (position+distance,
  no camera). Total budget envelope A$200-350 for complete build (lean - salvage where possible). Ribcage cage
  TIGHTENS when tense (one servo/cam) - machine grabs its own heart.
- Orientation: user leans LANDSCAPE, asked me to evaluate. Analysis: landscape breaks portrait=figure association
  (piece is a system not a body), lateral eye-tracking travel is much longer (eyes follow people walking past),
  machine fields read horizontally. Recommendation pending D4 landscape sketch.
- DECIDED: LANDSCAPE confirmed (user). D4 is current composition baseline.
- ADDED (user): more metal overall (plates, pipes, brackets, covers - not only gears).
- ADDED (user): thin wide-toothed gears rotate IN FRONT of some eyes (NOT the dominant eye) so the eye is
  intermittently covered - visible through gaps, occluded as teeth pass. Apply to REV4 and/or trapped eye.
  Passive drive off existing trains.
- FLESH TEXTURE direction (user): mostly GUNKY squishy flesh (adipose, membranes, wet glistening tissue),
  not striated muscle; some muscle accents OK (heart). Guides silicone/paint finish design.
- ISSUE (user): throat feels random/disconnected. FIX PROPOSED: make it the terminus of a visible airway path -
  bronchi merge into a trachea tube that runs toward the throat and is SEVERED mid-run (second cut, matches cut
  artery). Plus the throat gets its own disengaged "voice machinery" (drive belt slipped off pulley / clutch
  disengaged) - the machine built elaborate apparatus for speech, then disconnected it. Anchors throat into system.
- ADDED (user): thick clear mechanical pipes carrying blood - a PIPE HIGHWAY. Synthesis: paired mains
  (bright supply + dark return) running straight/level horizontally, rigid clear pipe in printed flange clamps,
  brutally geometric vs organic chaos. Organic vessels SPLICE INTO pipes via clamp/barb transitions (biology->
  plumbing boundary detail). Throat artery becomes a pipe branch with a tiny VALVE WHEEL turned CLOSED (blood
  cut off administratively) while trachea is torn (air cut violently) - two different acts. Hydraulics: series
  loop preferred for flow balance; parallel mains are supply/return pair. Watch total fluid volume; bleed air.

## OVERNIGHT BUILD 2026-12-16 (orchestration state)
Repo: github.com/Toom68/human-on-display (private, everything pushed incl logs/prompts)
Pipeline: cloud workers push branches -> orchestrator merges to main. Session IDs not recoverable in print mode;
follow-ups = fresh workers. Worker prompts in prompts/, logs in logs/workers/.
COMPLETED: W1 electronics research (research/electronics.md - Rd-03D radar, Pico 2 WH, PCA9685, full pin arch);
W2 fluids (series loop only, Kamoer pump, T1000 fluid, no non-staining dye exists);
W3 materials (Ecoflex, cabochon iris trick, permanent blood system); W4 mechanical (BOSL2/no serial chain/3 sub-trains).
W5 GEARS CAD done+merged (cad/gears: 65 gears, 43 verified meshes, 46 watertight STLs, 8 print plates).
W6 STRUCTURE CAD done+merged (cad/structure: frame ext, layer plates, rear cavity, wall mount, drilling template).
RUNNING: W7 eyes, W8 organs(gpt), W9 pneumatics, W10 firmware, W11 hydraulics, W12 printpkg, W15 ribcage,
W17 study piece, W18 renders.
ORCHESTRATOR NOTES: LAYOUT.md positions drifted vs W5 reality - reconcile at integration. Density gaps bottom-center
and top-center of gear field - filler pass needed. Budget truth in docs/BUDGET.md: full vision ~$970-1095 NOT $350 -
user must choose phased/trimmed/expanded in morning. Iris textures generated in assets/iris/.
03:45 UPDATE: integration fix wave merged (W23 positions/motors/clutches/pulse-chambers, W24 structure/depth/
plates/wall-mount, W25 firmware reluctant-eyes/deepidle/pinout, W26 art direction charter). W8 organs VM died
before pushing TWICE (cloud instability) - third attempt armored with retries. Booklet launched. Remaining:
organs, re-render v2, zip, brief. Remaining user decisions: organ depth >90mm options, trapped eye cut confirm,
frame finish, budget path.
08:15 FINAL: everything merged. Repo PUBLIC. Export zip 120MB in project root. W28 firmware codex-fixes
running (2 high findings: radar stuck-target, NaN thermal). v2 renders in renders/. MORNING_BRIEF final.
