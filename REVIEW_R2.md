# INDEPENDENT REVIEW R2 — ARTISTIC CREDIBILITY & ANTI-TACKINESS

**Reviewer:** R2 (Practical-Effects Artist & Horror-Art Critic)  
**Date:** 2026-12-16  
**Scope Reviewed:** `concepts/sketches/D5_final.png`, `docs/DESIGN_PROPOSAL.md`, `docs/FABRICATION.md`, `docs/LAYOUT.md`, `docs/DECISIONS.md`, `assets/iris/` (`contact_sheet.png`, `gen_iris.py`, `README.md`), `simulator/demo_output/*.png` & `behaviour_engine.py`, `research/fluids.md`, and CAD renders across `cad/eyes/renders/`, `cad/gears/layout/`, `cad/gears/renders/`, `cad/hydraulics/renders/`, `cad/pneumatics/renders/`, and `cad/structure/06_drawings/`.  
**Constraint respected:** Read-only review; zero design files modified.

---

## 0. EXECUTIVE VERDICT

**Will the piece as currently documented genuinely disturb, or mildly amuse?**

**Verdict: As currently documented and CAD'd, it will MILDLY AMUSE — and impress as an ambitious 3D-printed maker/steampunk prop — rather than genuinely disturb.**

A viewer walking into a room with the piece built literally from `D5_final.png`, `assets/iris/`, `cad/*`, and `docs/FABRICATION.md` will not feel quiet, lingering dread. Their first reaction will be: *"Whoa, cool 3D-printed animatronic Halloween prop — look, the eyes follow me, it has PC watercooling blood pipes, and a sign that says STOP TALKING!"*

That is a tragic waste, because **the underlying conceptual DNA is extraordinary**. A silent, traumatised machine-organism that startle-freezes when approached, breathes unevenly through a mechanical diaphragm, hides an eye that only watches an empty room, and occasionally suffers an internal metronomic "takeover" against its own erratic heart is **legitimate gallery-grade biomechanical horror**.

What drags it down into Spirit Halloween / Escape Room territory is not the concept — it is **over-explaining (literalism), all-plastic FDM material uniformity, craft-store eyes, PC-modding coolant pipes, orphan steampunk gears, and maximalist fake blood**. Every one of these is fixable before a single spool is committed, and fixing them mostly requires *restraint and subtraction*, not more money.

---

## 1. PRIORITISED ARTISTIC FINDINGS & CONCRETE DIRECTIVES

Findings are ranked **P0 (Prop-Killers: guarantees tackiness if unfixed)** → **P1 (Major Realism & Material-Truth Failures)** → **P2 (Composition, Density & Visual Hierarchy)** → **P3 (Behavioural Over-Acting)**.

---

### P0-1. The Procedural Irises & Square Servo Faceplates Will Immediately Read as a Hobby Robot Kit

**Where realism fails (directly observed):**
1. **`assets/iris/contact_sheet.png` & `gen_iris.py` are unusable.**
   - The crypt formula (`wob = 1 + 0.6 * np.sin(r * 40 + a0 * 7)` in `gen_iris.py` line 69) generates **literal floating wineglasses / chess pawns** arranged in a ring around the pupil.
   - `iris_crossed.png` applies a hard boolean angle mask (`quad = (th > 0.5) & (th < 1.8)`, line 99), producing a **razor-sharp red pie-chart slice** that looks like a broken CSS conic gradient, not ocular trauma.
   - All five irises share the same flat digital teal-grey palette with zero realistic collarette, zero organic melanin flecks, and zero fibrous depth.
   - Printing a 10 mm iris on home inkjet paper and PVA-gluing it behind a cheap A$4.76/100 craft glass cabochon (`docs/FABRICATION.md` §6.2, `FAB-3`) will look like **a flat paper sticker under a marble** at 1 metre — especially right next to sculpted silicone eyelids.
2. **The W7 eye CAD bezels (`cad/eyes/renders/dominant_neutral.png`, `hidden_peeking.png`, `trapped_pan_left.png`) scream "Arduino classroom kit".**
   - Every module presents a clean, flat, chamfered **60 × 60 mm square black PLA faceplate with 4 neat countersunk corner screw holes**. In `dominant_neutral.png`, the pink silicone lids poke through a tidy circular hole in a flat black project-box lid.
3. **The REV4 occluding gear (`cad/eyes/renders/rev4_occluding_covered.png`) looks like a plastic ninja star.**
   - Five huge flat rectangular paddles (`Ø79 mm`) bolted over a square servo box read as a cartoon flower or Lego part, not an industrial mechanism.
4. **The Crossed-Out Eye staple strategy (`docs/FABRICATION.md` §3.2) pulls its punch.**
   - Putting staples into the rigid PLA bezel *around* a clean moving eyeball reduces the user's visceral X-cut concept to decorative staples glued onto a plastic ring.

**Concrete Improvement Directives:**
- **Scrap `gen_iris.py` entirely.**
  - For **Dominant** and **Crossed-Out**, buy real **24 mm acrylic reborn doll eyes** (`MAT-A18`, A$13.20/pair — real multi-layer depth, optical corneal dome, natural sclera) and adapt the W7 eyeball cup to hold them. This single A$13 spend is the highest-ROI realism upgrade in the entire project.
  - For **REV4, Trapped, and Hidden**, source **CC0 macro photographs of real human irises** (varied natural colours: washed-out blue-grey for REV4, dark brown/amber for Trapped, pale watery grey-blue for Hidden) and print a 6×4" sheet at a commercial photo lab (Officeworks/Kmart kiosk, ~A$0.15) — dramatically sharper and more lightfast than home inkjet.
- **Bury every square faceplate.** No 60 × 60 mm 4-bolt square PLA bezel should ever be visible from the front. Dress sockets with irregular torn silicone flesh collars, recessed oxidised sheet-metal apertures, or overlapping machinery plates so eyes emerge from wounds and housings, not servo mounts.
- **Redesign `rev4_occluding_gear.scad`:** Replace the 5-paddle ninja star with a thin, **asymmetric spoked/slotted industrial shutter wheel** (varying aperture widths, bevelled edges, dark weathered steel finish) so it reads as an inspection/baffle wheel intermittently blinding the eye.
- **Crossed-Out Eye X-staples:** Sculpt a **fleshy silicone eyelid/membrane shroud** split by an X-incision and sutured *partially shut* with real rusted steel staples spanning the cuts, with the eyeball shifting *behind* the stapled gap and staring slightly off-target through the slit. That is genuinely horrifying.

---

### P0-2. Literalism & Theme-Park Signage ("STOP TALKING" Silver Plaque + 10 Video-Game Marker Notes)

**Where it is tacky / literal:**
1. **The plaque (`D5_final.png`, `docs/LAYOUT.md` line 20, `simulator/demo_output/*.png`):** A 155 mm wide bright silver trophy plaque centred at the bottom (`600–755, 568–594`) reading `• STOP TALKING •` in neat serif capitals.
   - In horror art, **explaining the backstory on a neat gallery title plate kills dread instantly**. It turns an uncanny organism into a Haunted Mansion / Escape Room prop with a punchline.
2. **Ten marker-note slots (`docs/FABRICATION.md` §8.2, `MN-1` through `MN-10`):**
   - `|||| |||` tally marks (`MN-6`), `"v2?"` with a cheeky question mark (`MN-7`), and `[hard line 1]` (`MN-10`) are pure horror-video-game clichés (*Portal* / *Outlast* / *BioShock* wall scrawls).
   - Real technicians do not write `"v2?"` or prison tally marks on equipment they are maintaining; they stamp cold, bureaucratic, indifferent markings.

**Concrete Improvement Directives:**
- **De-theatricalise `STOP TALKING`:** Since the phrase is a locked user anchor, **kill the 155 mm silver trophy plaque**. Stamp or etch it onto a small (`60–80 mm`), tarnished, oil-stained brass or stamped-aluminium industrial equipment tag (or an improvised, crookedly riveted Dymo/steel label) mounted **near the severed throat or tucked into the inner frame rebate**, partially dulled with grime — so the viewer *discovers* it on a second look rather than being hit over the head with it from 3 metres away.
- **Cut marker notes from 10 slots down to 3–4 strictly clinical marks:** Keep `V1` on the rib strut, `REV 4` near the cloudy eye, one dry shop dimension (`Ø4.0 x2 →`), and a cold administrative mark by the throat valve (`CLOSED` or a stamped inspection mark). **Delete** the tally marks (`MN-6`), **delete** `"v2?"` (`MN-7`), and **delete** `MN-10` (no edgy "hard line"). Let the torn trachea and shut valve do the talking.

---

### P0-3. The "Pipe Highway" Will Read as a Custom Gaming PC Watercooling Loop, Not Circulation

**Where realism fails:**
1. **Zero visible pulse in the hero pipes:** `research/fluids.md` §5.3 explicitly admits: *"Uniformly filled red tubing doesn't show motion by itself."* Rigid 12 mm OD clear acrylic pipes cannot flex or twitch. In `D5_final.png` and `simulator/demo_output/*.png`, the pipe highway is drawn with bright animated pink dashes — in physical reality, it will be **two dead-static, glossy cherry-red plastic rods** running 800 mm straight across the board.
2. **Single fluid = identical colour in both mains:** `docs/DESIGN_PROPOSAL.md` calls for bright red supply + dark return, but both mains are 12 mm OD clear acrylic on one series loop carrying the exact same **Thermaltake T1000 Red** PC coolant (`HYDRAULICS.md` §1). `docs/FABRICATION.md` §7.3 forbids painting/solvent on the acrylic mains — meaning supply and return will look **identical**.
3. **Chunky 3D-printed plastic plumbing (`cad/hydraulics/renders/sheet_1_clamps_junctions.png`, `sheet_2_valve_pump_bulkhead.png`):** The junction blocks (`02_junction_tee_detour`), valve body (`03_valve_body`), and printed PETG thumbscrews (`01_clamp_thumbscrew_m3`) look like **black Lego/Nerf bricks**, not industrial hydraulic fittings.
4. **Abysmal artistic ROI:** The live fluid loop burns **A$159–251** (half to all of the original A$200–350 budget), 37 printed parts, leak sensors, and permanent staining risk to deliver two static PC-modding tubes.

**Concrete Improvement Directives:**
- **If keeping the live liquid loop:**
  1. **Break the "gaming PC" gloss:** Lightly frost/matte the acrylic mains near clamps with 0000 steel wool + grime so they read as aged laboratory sight-glass, not Corsair hardline tubing.
  2. **Differentiate supply vs return physically:** Use a **smoked/dark-tinted** sleeve or larger-ID dark-tinted return tube (not identical 12 mm clear acrylic), and darken the fluid slightly toward deep venous oxblood (T1000 Red straight reads as fruit-punch / gaming coolant).
  3. **Put the pulse where the eye can actually see it:** Add 1–2 **ultra-thin, soft compliant silicone "aneurysm" chambers** (6–8 mm soft silicone upstream of a restriction, right beside the heart and lung splice) that physically *swell and throb* on every peristaltic beat — OR test a controlled micro-bubble/suspended dark mica trace in Phase 0. If the pulse is invisible at 1.5 m, **do not spend A$250 on a pump**.
  4. **Replace printed PETG thumbscrews and blocky clamps with real hardware** (stainless mini jubilee clips, brass barbs, steel M3/M4 socket-head cap screws). Real metal next to wet silicone sells the illusion; printed plastic flanges betray it.
- **Strongly consider Phase-1 deferral (`docs/MORNING_BRIEF.md` Option B):** Sealed, oil/gel-filled dark-red vessels + mechanically twitching silicone arteries around the heart cost ~A$20, never leak, never look like a gaming PC, and free A$200+ for real eyes, real steel, and better silicone moulds.

---

### P1-1. 95% 3D-Printed Plastic Uniformity + The Kmart Foil-MDF Frame Silhouette

**Where material truth fails:**
1. **The Kmart foil-wrapped MDF frame (`A$20`) + 20-piece printed PLA extension (`cad/structure/06_drawings/cross_section_z_stack.png`, `layout_zones_914x610.png`):**
   - Trying to gel-stain over printed wood-grain paper foil (`docs/FABRICATION.md` §5.1) on a 15 mm thin poster frame bolted in front of a **75 mm deep box made of 20 segmented 3D-printed PLA blocks** will look like a dorm-room poster frame glued onto a segmented plastic tub the moment anyone views it from off-axis.
2. **Rigid 3D-printed "slipped slack belt" (`cad/pneumatics/renders/ASM_throat_voice_views.png`):**
   - Look at `ASM_throat_voice_views.png`: the throat voice machine sits on a neat `84 × 72 mm` rounded-rectangle Warhammer-terrain tray, and the "slipped off drive belt" is modelled as a **solid, rigid 3D-printed plastic loop**! At 50 cm, a rigid plastic loop pretending to be a limp rubber belt is comedy.
3. **All-plastic "metal" (`preview_gears_and_pinions.png`, `preview_mechanisms.png`, `ASM_lung_drive_views.png`):**
   - 65 printed gears, printed brackets, printed pipe clamps, printed valve wheel, printed eye bezels, printed bellows housing, printed chain — even with graphite buffing and Dirty Down Rust, an all-FDM surface has the same soft fillet radii and lightweight plastic sheen everywhere.

**Concrete Improvement Directives:**
- **Fix the frame silhouette:** Drop the fake wood-grain paper foil completely — use the **matte-black frame** (or a real thrift-store/salvaged timber frame) and wrap the 75 mm side perimeter in a **continuous strip of matte-black aluminium angle/flat bar** (Bunnings, ~A$15–20, zero woodwork) or continuous black bookcloth/vinyl so the 20 printed extension seams are 100% hidden.
- **Inject 20–30% real metal and real rubber where the eye lands:**
  - **Ribcage:** Bend from **real 4–6 mm mild steel rod or flat bar** (Bunnings, ~A$6), hammer-marked, heat-blued, and chemically rusted. Never 3D-print the ribcage if it is the central sculptural metaphor!
  - **Throat voice belt:** Delete the rigid printed belt STL and drape a **real black rubber O-ring or salvaged printer/cassette belt** loosely off the pulley; delete the `84 × 72 mm` rounded-rectangle tray and bolt the pulleys/reed housing straight to a weathered steel plate or the main board.
  - **Chain run (`LAYOUT.md` line 59):** Use **real salvaged bicycle/mini-roller chain or Bunnings steel jack chain**, not printed PLA links.
  - **Fasteners & hardware:** Real blackened/stainless M3/M4 socket-head bolts, brass barbs, stainless jubilee clips, and 2–3 **real salvaged sheet-metal inspection plates** (oxidised steel or brushed dark aluminium) so real metallic specular reflections anchor the painted PLA gears around them.

---

### P1-2. "Heavily Bloodied Everywhere" (14 Zones) + Kmart Acrylics + X-27 Chemistry Error = Haunted-House Gore

**Where realism fails:**
1. **Too much blood, too bright, too evenly distributed (`docs/FABRICATION.md` §2.4):**
   - Fourteen blood sites (`BL-1` through `BL-14`) including drips onto the frame rail and spatter across 3 gear zones is **haunted-house maximalism**. When a beginner paints 14 blood zones with `$8 Kmart acrylics` (`MAT-A6`) + `Tamiya X-27 Clear Red`, the result almost always reads as **ketchup / barbecue sauce / Spirit Halloween**.
   - Real biological/industrial horror is **far more unsettling when blood is restrained and mostly dead-brown/black**, while the broader machine is stained with **dark machine oil, oxidized rust, greasy dust, and amber-yellow serous exudate**.
2. **Chemistry bug in `docs/FABRICATION.md` §2.2 (line 266):**
   - *"add 1 drop black acrylic per ~2 mL X-27"* — Tamiya X-27 is an **alcohol-solvent acrylic**; mixing water-based Kmart craft acrylic into it causes **curdling/gumming**. Use Tamiya X-19 Smoke / X-1 Black or alcohol ink instead.
3. **Lightfastness (reinforcing W22):** `$8` student crimson acrylics/oils fade to cheap pink/orange under indoor light within months.

**Concrete Improvement Directives:**
- **Cut blood coverage by 60–70%.** Restrict *fresh wet glossy red* (`B2`/`B3-F`) to **2–3 surgical focal points only**: the two flesh-jammed gears (`STATIC_01`/`02`) and deep inside the stapled X-eye slit.
- **Replace the remaining blood zones with industrial/biological fluids:** dark burnt-umber/black machine grease around bearings, dry orange-brown rust scale at rivets, and **translucent amber-yellow serous seepage** (clear acetoxy + tiny yellow ochre + touch burnt umber) around flesh-to-metal collars.
- **Upgrade crimson pigment (+A$10):** Buy one artist-grade tube of **Permanent Alizarin Crimson (PV19)** + **Burnt Umber (PBr7)** so dried blood stays deep, believable oxblood-sepia instead of fading to candy pink.

---

### P1-3. Silicone Organ Realism Will Fail on Un-Smoothed FDM Moulds & Crumpled-Foil Sheets

**Where realism fails (`docs/FABRICATION.md` §1.2, §1.6):**
1. **FDM layer lines on wet-glazed silicone:** The "lean path" skips filler/primer and relies on wet-sanding bare PLA/PETG. Ecoflex 00-30 reproduces **0.08 mm FDM stair-stepping and fingerprints with microscopic fidelity**. A wet-gloss silicone heart or lung showing faint topographic 3D-printer rings instantly breaks the illusion.
2. **Crumpled-foil flesh sheets (`§1.6`):** Pouring Ecoflex onto crumpled foil creates **sharp, geometric paper-crease facets** that look like silicone poured on foil, not adipose tissue or wet fascia.

**Concrete Improvement Directives:**
- **Never skip mould smoothing on the Hero Organs (Heart + Lungs).** Smooth the mould cavities with primer-filler + wet-sand + clear acrylic sealer (passing gate `G1`), **or** sculpt the final 2–3 mm of organic texture (adipose lobules, coronary grooves, visceral pleura) in sulfur-free Monster Clay / oil clay over a rough printed core before moulding.
- **Kill foil-crease facets on flesh patches:** After demoulding flat sheets, stipple torn natural sea-sponge texture in thinned acetoxy caulk over the surface and pull fine **fascia strands** with a soapy toothpick so the edges dissolve organically into the metal.
- **Keep silicone dust-free:** `FABRICATION.md` §4.4 admits acetoxy-glazed silicone grabs dust. Unprotected glossy silicone in a Brisbane bedroom will become a **grey lint magnet** within 3 weeks. Dust *all* non-wet areas thoroughly with matte silicone powder/cornflour, and keep wet glaze strictly to tiny recessed crevices and crests where lint won't turn the whole organ fuzzy.

---

### P2-1. Composition, Orphan Steampunk Gears, and Visual Clutter (`D5_final.png` vs `gear_layout_topview.png`)

**Where composition and density fail:**
1. **Sticker-book collage (`D5_final.png`):** Every quadrant has an evenly spaced item pinned onto a dark brown vertical-slat background (which reads like **1970s basement wood panelling**). There is no brutal negative space, no architectural housing, and nowhere for the viewer's eye to rest.
2. **Floating orphan gears (`cad/gears/layout/gear_layout_topview.png`):** `STATIC_03`, `STATIC_04`, `STATIC_05`, `STATIC_06`, and `STATIC_07` sit completely alone in vast empty black corners, meshing with *nothing*. Isolated gears glued onto a flat board are the #1 hallmark of **cheap steampunk**.
3. **The Pipe Highway bisects the canvas:** Running two dead-straight bright red bars at `y=365–392` (60% down the board) cuts the artwork cleanly into an "upper shelf" and a "lower basement" where the lungs look dumped.
4. **The Lungs & Bellows (`D5_final.png`, `cad/pneumatics/renders/ASM_lung_drive_views.png`):**
   - In `D5_final.png`, the two lungs read as **two isolated pink potatoes/kidneys** with a beige noodle (`trachea`) awkwardly crossing diagonally over the pipe highway.
   - In `ASM_lung_drive_views.png`, the flat bellows assembly is **273.5 × 252.7 mm** — almost a quarter of the entire board — and looks like a beige 3D-printed HVAC louvre vent.
5. **Five eyes is maximalist overload:** As `docs/MORNING_BRIEF.md` notes, the user originally wanted 3–4 eyes and it drifted to 5. Five eyes + heart + 2 lungs + throat + 65 gears + 2 pipes + 5 little mechanisms + 4 flesh patches + 10 notes + plaque = **theme-park busyness**.

**Concrete Improvement Directives:**
- **Delete every floating orphan gear (`STATIC_03..07`).** Every static/jammed gear must visibly belong to a broken/stalled train, sit half-buried under a sheet-metal cover plate, or be crushed inside a flesh mass. Zero decorative glued-on gears.
- **Replace the flat "wood-slat" background with layered dark industrial architecture:** Add 2–3 asymmetric **dark patinated steel/aluminium cover plates** with rough inspection cutouts, riveted seams, and genuinely deep black shadow cavities (`20–30 mm`) so the organism feels *trapped inside a machine chassis*, not glued onto a corkboard.
- **Cut from 5 eyes to 4 (drop `Trapped` or merge `Trapped` + `REV4`):** Keep **Dominant** (unsettlingly human, blinking), **REV4** (clouded, behind asymmetric shutter wheel), **Crossed-Out** (stapled X-shroud, off-target), and **Hidden** (empty-room peek). Tighter hierarchy, less cartoon-monster clutter, saves ~A$30 and 1–2 servos.
- **Partially swallow the Pipe Highway:** Let one flesh patch and one dark steel cover plate **physically overlap/clamp across** sections of the pipes so the organism and the plumbing fight for territory instead of neatly dividing the board into upper/lower shelves.
- **Recess/darken the Lung Bellows:** Hide the boxy frame of `ASM_lung_drive_views.png` behind a dark steel cutaway plate so only its **black pleated diaphragm and steel crank rod** are glimpsed working behind the lungs — not a 273 mm beige plastic radiator.

---

### P3-1. Behavioural Risk: Amusement-Park Animatronic Over-Acting (`simulator/demo_output/*.png`)

**What is genuinely disturbing (DO NOT LOSE THESE):**
- **Startle-freeze (1–2 s dead stop)** on approach — authentic prey-animal dread.
- **Hidden eye peeking only when alone** and snapping back into shadow on entry — deeply eerie peripheral payoff.
- **Crossed-out eye tracking slightly off-target** — subtly wrong in a way viewers *feel* before they consciously notice.
- **Takeover attempt (metronome regularity vs erratic heart fighting back)** — the single most original and haunting artistic idea in the entire project.

**Where the simulator drifts into gimmickry:**
1. **Eager synchronized eye-lock (`03_tense_multiperson.png`):** All eyes snapping cleanly to track a passerby in unison risks reading as a **Haunted Mansion portrait gimmick** ("haha, the eyes follow me!").
2. **32 bpm TENSE lung pumping (`03_tense_multiperson.png`):** Pumping a 273 mm bellows at 32 breaths/min (~1.8 s/cycle) with a 37 mm gearmotor + 4 gear trains + 13 micro-servos will sound like a **noisy toy factory / sewing machine**, destroying silent dread.
3. **Predictable state-machine triggers:** If the exact same 0.45 s / 0.90 s / 1.35 s cascade fires every time someone walks past, viewers "solve" the motion sensor within 30 seconds and stop feeling unease.

**Concrete Improvement Directives:**
- **Make eye tracking reluctant, broken, and staggered:** Dominant eye locks on *after* a tense beat of stillness; REV4 lags 1.5–2.5 s behind and occasionally drifts off-target; Crossed-out eye twitches and stares *past* the viewer's shoulder; occasionally one eye refuses to look at the viewer at all.
- **Cap TENSE breathing at 16–20 bpm (shallow, hitched, suffocated gasps, not 32 bpm panting):** Quieter acoustically, and *suppressed* fear is ten times creepier than frantic panting.
- **Add non-response & variable freeze duration:** Occasionally hold the startle-freeze for an uncomfortable 4–6 seconds, or remain stubbornly still/exhausted so the piece feels *alive and unpredictable*, not a motion-triggered Halloween prop.

---

## 2. TOP 6 RESTRAINT & MATERIAL-TRUTH CORRECTIONS (DO THESE FIRST)

If the team executes nothing else from this review, do these six things — they are the exact line between *maker prop* and *unsettling art*:

1. **Real eyes & buried sockets:** Scrap `gen_iris.py`; buy 24 mm acrylic reborn eyes (`MAT-A18`) for Dominant & Crossed-Out, lab-printed macro human iris photos for the rest, bury every 60 × 60 mm square PLA bezel under flesh/metal, and put the X-staples across a fleshy silicone shroud over the Crossed-Out eye.
2. **Kill the literalism:** Replace the 155 mm silver `STOP TALKING` plaque with a small, tarnished, oil-stained industrial equipment tag tucked near the throat/rebate; cut marker notes from 10 to 3–4 strictly clinical marks (no tally marks, no `"v2?"`, no edgy hard line).
3. **Inject 20–30% real metal & rubber:** Real bent mild-steel ribcage (not PLA), real rubber O-ring for the slipped throat belt (not rigid printed plastic!), real steel chain, real stainless jubilee clips/brass barbs/steel socket screws, and 2–3 real weathered sheet-metal cover plates.
4. **Fix or defer the "PC watercooling" pipe highway:** Either frost/age the pipes, differentiate return colour, and add visibly throbbing soft-silicone pulse chambers — or defer the A$250 live fluid loop in Phase 1 so the piece isn't dominated by two dead-static glossy red acrylic rods.
5. **Cut blood by 65% & smooth the organ moulds:** Restrict glossy red blood to 2–3 surgical focal points; use dark oil, rust, and amber serous seepage everywhere else; upgrade crimson to Permanent Alizarin (PV19); fix the Tamiya X-27 solvent mismatch; never cast hero silicone organs in un-smoothed FDM moulds.
6. **Fix the silhouette & orphan gears:** Drop the Kmart fake-wood foil wrap in favour of a continuous matte-black shadow-box perimeter (hiding all 20 printed extension seams), delete floating orphan gears (`STATIC_03..07`), recess the 273 mm bellows housing, and cut from 5 eyes down to 4.
