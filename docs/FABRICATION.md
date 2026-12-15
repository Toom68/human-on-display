# HUMAN ON DISPLAY — FABRICATION & FINISHING MANUAL (W19)

**What this is:** the hands-on procedure book that turns printed PLA/PETG, cast silicone and steel into wet, rusted,
flesh-gunked machinery. Every step has quantities, times, a `TEST FIRST` gate where failure is expensive, and a
failure/recovery note.

**Sources:** `research/materials.md` (primary — BOM lines cited as **MAT-A#** = Table A row #, **MAT-B:name** = Table B
optional row), `docs/DESIGN_PROPOSAL.md`, `docs/LAYOUT.md`, `cad/gears/GEARMAP.md` §4/§6, `cad/eyes/EYES.md`,
`cad/pneumatics/PNEUMATICS.md`, `cad/hydraulics/HYDRAULICS.md`, `research/electronics.md`, `research/mechanical.md`.
New listings verified by W19 in the browser on 2026-12-16 are cited as **FAB-#** with URLs (§10).

**Coordinates:** board coordinates in mm, origin **bottom-left** of the 914 × 610 face (per `docs/LAYOUT.md`).
(read the Y-axis caveat below). Where `LAYOUT.md` and the W5 gear CAD disagree, the CAD position (`GEARMAP.md`) is used
and the drift is flagged.

**Gravity direction (conflict #7):** `LAYOUT.md`'s header says origin bottom-left, **Y up**, but its own labels read
as **Y down** (throat (855,140) "exiled upper-right"; P-c (70–180, 510–595) "bottom-left corner"; (490,120)
"top-center"). `STRUCTURE.md` notes the sketch SVG uses Y-down (`Y_cad = 610 − Y_svg`). Until this is reconciled,
this manual gives every blood run as a distance **"floor-ward" (FW)** — toward the floor with the piece hanging —
and never as a +y/−y value. Coordinates here only locate a *source*.

## 0. Honesty register — read before buying anything

| Status | Meaning in this manual |
|---|---|
| **PROVEN (general)** | Widely documented practical-effects technique, cited in `research/materials.md`. Not yet done on *this* build. |
| **PLAUSIBLE — TEST FIRST** | Chemistry/mechanics say it should work; must pass the stated test gate on scrap before touching real parts. |
| **UNVERIFIED** | Supplier, price, spec, quantity or timing not confirmed against a live listing/datasheet. |

Nothing in this manual has been physically executed on this artwork yet. Times below are at ~23 °C unless stated;
**Brisbane summer (28–32 °C, high humidity) shortens silicone pot life and lengthens stain/acrylic cure** — magnitude
UNVERIFIED, so work in the coolest part of the day and always run the gate tests in the same conditions as the real job.

**Integration conflicts found while writing this (Orchestrator please resolve):**

1. **Eye cabochon size.** `docs/DECISIONS.md` says eyes use a *25 mm* cabochon over a 25 mm iris print
   (`assets/iris/`). The W7 eyeball (`cad/eyes/scad/eye_params.scad`) is Ø24 mm with an **Ø11 mm × 1.8 mm iris
   well**. A 25 mm iris on a 24 mm ball leaves no sclera (reads as an alien eye, not a human one). This manual uses
   the CAD as-is: **iris print scaled to Ø10 mm under a 10 mm glass dome cabochon** in the 11 mm well (FAB-3, verified,
   A$4.76/100). 25 mm cabochons (MAT-A19) are re-used only for the hidden eye "full-face" variant (§6.3, optional).
2. **Lung wall thickness.** `materials.md` §1.3 says 2.5–3.5 mm front wall; `PNEUMATICS.md` says 1.5–2.0 mm to keep
   pressure < 3.5 kPa. Pressure scales roughly linearly with wall thickness. This manual casts **2.0 mm nominal**
   and gates on a measured 15 mm inflation (§1.6).
3. **Graphite on gears.** `materials.md` §7.2 recommends graphite powder buffing; `mechanical.md` says avoid loose
   graphite (conductive dust, contaminates blood/flesh paint). Resolution here: graphite is **buffed into a sealed
   finish on non-contact faces only**, never loose on teeth, never within 100 mm of the radar or any open electronics
   (§3.1).
4. **Radar window vs top-centre flesh patch.** Radar sits behind the board at **(457, 80)** (`LAYOUT.md`); the
   top-centre flesh patch spans x 330–450. With the keep-out in §7.4 (Ø70 mm → x 422–492), the patch must stop at
   **x ≤ 415** within 35 mm of the radar's y-coordinate.
5. **Position drift.** Cam-tapper: GEARMAP `(596.7, 182.1)` vs LAYOUT `(655, 500)`. Chain run: GEARMAP
   `(665,58)→(801,68)` vs LAYOUT `(660–810, 556–570)`. Voice pulley: GEARMAP `(855, 435)`. Maps below use GEARMAP.
6. **Silicone budget is tight.** `materials.md` estimates ~870 g of the 0.91 kg Ecoflex kit (MAT-A1) is consumed.
   That leaves ~40 g for failed pours. Flesh *webs* and blood therefore use acetoxy caulk (MAT-A3), not Ecoflex. Budget
   a second kit if any organ needs a re-cast.
7. **Y-axis direction** in `LAYOUT.md` is ambiguous (see "Gravity direction" above). Affects every gravity run
   and the region names used for flesh patches and maker notes. Resolve before painting.

---

## 1. Silicone organ casting (Ecoflex 00-30)

### 1.1 Safety & workspace
1. Nitrile gloves (FAB-U1, UNVERIFIED listing). **Latex gloves and sulfur-containing clays inhibit platinum cure**
   (PROVEN general, `materials.md` §1.4) — no latex gloves anywhere near uncured Ecoflex.
2. Ventilate for turpentine, acetoxy caulk (acetic acid) and aerosols. Work outdoors/garage door open.
3. Eye protection for spraying and the rust bath.
4. Dedicated tools: disposable cups (graduated), paddle-pop/tongue-depressor sticks, a 0.1 g digital scale
   (0.01 g jeweller's scale preferred for pigments) — FAB-U2, UNVERIFIED listing.
5. Level surface; check the mould sits level with a phone spirit-level app.

### 1.2 Mould preparation from printed masters / printed moulds
Print organ moulds/masters in PLA or PETG at **0.08–0.12 mm adaptive layers** (lean path from `materials.md` lean
cut, item 2), 3–4 walls.

1. **Sand:** wet-sand all cavity surfaces 400 → 600 grit (MAT-A12). Keep layer lines on *skin* areas you want
   textured; remove them on smooth membrane areas.
2. **Fill (optional, not lean):** steps and seams with Timbermate (MAT-A13), dry 30–60 min (UNVERIFIED for thin
   skims), re-sand 400. Then 2 light coats Polycraft Primer Filler (MAT-A11), 15–20 min flash between coats
   (UNVERIFIED — follow can), dry 24 h, wet-sand 600.
3. **Seal (if primer/filler used, or if the inhibition test fails):** 2–3 thin mist coats of Rust-Oleum Clear Ultra
   Matt (MAT-A10) or clear acrylic, **dry 24 h** (`materials.md` §1.4).
4. **Undercut check:** cured silicone mechanically locks into FDM lines and undercuts. Any undercut > ~1 mm
   (UNVERIFIED threshold) on a rigid printed mould will tear the cast on demould — split the mould or fill it.
5. **Release:** either
   - **Ease Release 200** (MAT-B:Ease Release): 2 light mist coats, 5 min apart, then 15 min dry; or
   - **Lean:** petroleum jelly 1 : 3 mineral turpentine (MAT-A4), brushed whisper-thin, wiped nearly dry with
     lint-free cloth, flash **15 min**. Pooled jelly = shiny blobs and orange-peel on the cast surface.

> ### `TEST FIRST` — G1 Cure inhibition (MANDATORY, `materials.md` §1.4)
> 1. Mix **10 g** Ecoflex 00-30 (5 g A + 5 g B).
> 2. Smear on a scrap of the *exact* mould material + primer + sealer + release combination you will use.
> 3. Wait **4 h**. Peel. **PASS:** underside fully cured, dry, not sticky. **FAIL:** tacky/gooey underside.
> 4. On FAIL: seal with 2–3 thin clear acrylic coats, dry 24 h, re-test. Change filament brand if it still fails.
> Repeat G1 for every new filament spool, primer or release product.

### 1.3 Pigment recipes (intrinsic colour)
Use **only silicone pigments** (MAT-A2, Barnes platinum-safe range). **Never** water-based acrylics or food colouring
in uncured platinum silicone (`materials.md` §1.5). Keep total pigment **< 2–3 % by weight**; organs need far less.

Weights per **100 g mixed Ecoflex**. "Tip" = the amount picked up on the last 2 mm of a toothpick (~0.02–0.05 g,
UNVERIFIED estimate — weigh your own tip once on the 0.01 g scale and write it down).

| Batch | Use | Pigment per 100 g | Look target |
|---|---|---|---|
| **ADIPOSE-A** (default flesh) | flesh patches, lung surfaces, membranes | yellow 1 tip + flesh/white 1 tip + red-brown ½ tip | waxy pale-yellow, milky, translucent ≥ 3 mm deep |
| **ADIPOSE-B** (fatty deposit) | fat pads around heart grooves, jammed-gear packing | yellow 2 tips + white ½ tip | butter-yellow, more opaque |
| **MEMBRANE** | eyelid skin, thin webs cast in sheet | flesh 1 tip + red ¼ tip | thin, pink-grey, see-through at 1 mm |
| **HEART-MUSCLE** | heart body | red 2 tips + red-brown/umber 1 tip + blue ¼ tip | deep muted crimson-brown, NOT fire-engine red |
| **ISCHAEMIC** (throat tissue) | under-perfused throat tissue | flesh 1 tip + blue ½ tip + yellow ½ tip | grey-violet, sallow |

Lean path (`materials.md` lean cut item 3): skip MAT-A2 and cast **untinted** (milky translucent already reads as pale
adipose), then do *all* colour externally with §1.8 silicone paint.

**PLAUSIBLE — TEST FIRST:** artist oil paint as an intrinsic pigment. Some oil paints contain driers/sulfur compounds
that may inhibit cure. Only use after a 10 g G1-style test with that exact tube.

### 1.4 Mixing & pouring — degassing-free technique (small parts ≤ ~250 g)
Ecoflex 00-30: **1A : 1B** (by weight or volume, Smooth-On TDS — confirm on your kit label), pot life **45 min**,
demould **4 h** at ~23 °C (`materials.md` Table 1.2). No vacuum chamber is assumed.

1. **Pre-stir** Part B (and A) in their tins for 30 s each — fillers settle.
2. **Weigh** A into cup 1, B into cup 2. Add pigment to **Part B** and stir until streak-free (pigment hides better
   in one part, easier to judge).
3. **Combine** B into A. Stir **3 min** slowly, scraping sides and bottom, keeping the stick submerged — do not whip.
4. **Box-pour**: pour into a second clean cup, stir 1 min more (kills unmixed tacky streaks from the first cup walls).
5. **Rest 2–3 min**; tap the cup on the bench 20–30 times so bubbles rise.
6. **Print coat:** brush a **thin 0.5–1 mm coat** into the mould detail with a cheap chip brush, pushing into every
   corner. Wait **10–15 min** for bubbles in that coat to surface; pop them with a toothpick or a quick pass of a
   hairdryer on low (no heat gun).
7. **Thin-stream pour** from **20–30 cm** height into the **lowest point** of the mould only, letting it self-level.
   The thin stretched stream bursts bubbles.
8. Tap/vibrate the mould 1–2 min (an electric toothbrush pressed to the mould side works, UNVERIFIED).
9. **Cure** level, covered from dust, **4 h minimum**; leave **overnight (12–16 h)** for thin parts that will be
   stretched (lungs, eyelids). Brisbane humidity does not affect platinum cure; heat speeds it.

**Hollow shells (heart shell 4–5 mm, lung domes 2.0 mm):** slush/brush method — 3–4 brushed coats of **20–30 g**
each, **20–30 min apart** (until tacky but not liquid), each coat tinted identically. Measure thickness with a
pin pushed through the wet coat and marked on the pin. Seal the back plate by casting fresh Ecoflex onto the cleaned
cured shell (`materials.md` §1.4 bond method 2).

**Failure modes:**
| Symptom | Cause | Recovery |
|---|---|---|
| tacky/greasy surface where it touched the mould | cure inhibition | Discard; re-seal mould; redo G1 |
| tacky streaks | unmixed material from cup wall | Cut out; box-pour next time |
| pinhole skin | trapped surface bubbles | Hide under §1.8 paint; next time brush print coat |
| cast curing in the cup | hot day, big batch | Split into ≤ 100 g batches; work early morning |
| torn on demould | undercut / too thin | Bond with fresh Ecoflex or Sil-Poxy (MAT-B:Sil-Poxy) |

### 1.5 Demoulding & seaming
1. At ≥ 4 h, test a hidden edge with a fingernail — **no dent-recovery stickiness**. If doubtful wait overnight.
2. Release the edge all round with a fingertip, then peel **slowly, low angle**, supporting thin areas with fingers.
   A splash of soapy water run under the edge helps the release.
3. **Trim flash** with sharp small scissors (curved nail scissors) — not a knife on soft silicone (it drags).
4. **Seam lines:** cut off proud seams flush. Fill any step with Ecoflex brushed on, or use the acetoxy paint (§1.8)
   which levels small steps. Do not sand Ecoflex 00-30 (it tears/pills).
5. **Strip release:** scrub every cast with a stiff chip brush and **turpentine or 99 % IPA** (`materials.md` §1.5,
   "NON-NEGOTIABLE"); dry **1 h**. Skipping this = paint peels.

### 1.6 Organ-specific notes
**Lungs (big ~150 mm at (710,440), small ~110 mm at (400,470)):**
1. Cast hollow domes in ADIPOSE-A + a tip extra white for a frothy, bubbly lung tone; 2.0 mm front wall; 5–6 mm
   rear flange (`materials.md` §1.3, `PNEUMATICS.md`).
2. Texture the master with shallow 2–4 mm lobule dimples — lungs, not muscle.

> **`TEST FIRST` — G2 Inflation:** clamp the cured lung in its backplate, feed with a 50 mL syringe or the bellows.
> PASS = **~15 mm forward rise** with no ballooning bubble at thin spots; returns flat in < 1 s. Thin spot balloons →
> brush on a 0.5 mm patch of matching Ecoflex inside, cure overnight, retest. Too stiff → next cast 1.5 mm.

**Heart (~130 mm tall, apex down-left, centre (190,240), protrudes ~40 mm):**
1. Hollow **4–5 mm shell** (`materials.md` §1.3) in HEART-MUSCLE.
2. **Muscle accents:** before casting, scribe shallow fibre lines (0.3–0.5 mm deep, spiralling around the apex) into
   the primed master with a needle. This is the *only* striated organ.
3. **Marble fat:** while the print coat is wet, brush 3–4 thin strips of ADIPOSE-B along the coronary groove paths
   (one around the base, one diagonally down the front). They cure as yellow fat tracks under the red.
4. External finish: §1.8 heart glaze.

**Flesh sheets (patches, packing):**
1. Pour ADIPOSE-A/B **3–6 mm** thick onto crumpled-then-flattened foil or baking paper on a tray (`materials.md`
   §1.3); vary thickness by tilting.
2. Cure overnight, tear (don't cut) edges for organic margins. Used in §4.

### 1.7 Eyelid skin membranes (dominant eye only)
Approach (recommended in `materials.md` §6.2 / `EYES.md`): rigid printed lid shells + thin silicone skin.

1. Print a **1.0 mm-tall open rectangle shim frame** (80 × 60 mm inside) and tape it to a sheet of glass or a glossy
   tile wrapped in baking paper.
2. Mix **15 g** MEMBRANE batch. Pour into the frame and draw level with a paddle-pop stick riding on the shim.
3. Before it gels (≤ 30 min), drag a dry stiff brush across one end to create fine skin creases.
4. Cure **overnight**. Result: 1.0 mm sheet; target **1.5 mm at the lid body tapering to ~0.5 mm at the margin**
   (`materials.md`) — achieve the taper by stretching slightly while bonding.
5. Cut lid skins oversize by 3 mm; bond to the cleaned (IPA) printed lid using acetoxy caulk (MAT-A3) pushed
   **through the anchor holes** so it rivets mechanically, or Sil-Poxy (MAT-B, as `EYES.md`). Tuck the perimeter
   behind the bezel.
6. **Clearance check:** 0.8–1.0 mm radial gap between lid skin and eyeball everywhere (`materials.md`).

> **`TEST FIRST` — G3 Lid run:** drive the lid servo through full travel 50 times. PASS = no rubbing on the
> eyeball, no servo buzz at closed position (**never overdrive closed**, `EYES.md`). Rubbing → trim skin at margin.

### 1.8 Silicone surface paint (external colour, all organs)
Recipe (`materials.md` §1.5): **Selleys Clear Glass Silicone** (MAT-A3, 100 % acetoxy) + **artist oil paint**
(MAT-A5) + **Diggers Low Odour Turpentine** (MAT-A4).

| Ingredient | Base glaze (per batch) |
|---|---|
| Acetoxy caulk | 10 mL (≈ a 30 mm bead pushed into a cup) |
| Turpentine | 10–20 mL (1 : 1 to 2 : 1 solvent : caulk by volume; **start 1 : 1**) |
| Oil paint | pea-size total (~0.5 mL), per colour table below |

1. Stir caulk + turps to thin-cream consistency; add oil paint; stir 1 min. Usable **~10–20 min** (UNVERIFIED —
   it skins as acetic acid evaporates); mix small.
2. **Stipple** with torn makeup sponge or stiff brush in **translucent layers**; build 3–6 layers, **30–60 min between**.
3. Full cure **24 h** before handling/flexing.

| Organ | Layer sequence (oil colours from MAT-A5 set) |
|---|---|
| Adipose flesh | yellow ochre + white wash → burnt sienna mottling in pits → crimson capillary flecks (fine liner) → clear wet glaze on crests |
| Heart | crimson + burnt umber deep wash in grooves → crimson + touch white on raised fibres → yellow ochre fat tracks → blue-violet thin veins → surgical marker lines in black acetoxy paint, fine brush (markers do not bond to silicone) |
| Lungs | pink (crimson + white) mottle → blue-grey bruising in lobule pits → very sparse black specks |
| Throat tissue | ISCHAEMIC base + grey-violet wash → yellow-green at edges (sallow) → *no* wet glaze (dry, starved) |

> **`TEST FIRST` — G4 Paint bond:** paint a cured offcut (e.g. G1 test patch). After 24 h, stretch it 50 % twenty
> times and rub with a dry finger. PASS = no flaking, no tack. Tacky → too much turps; redo at 1 : 1. Flaking →
> release not stripped (§1.5 step 5).

**Do not use on silicone:** acrylics, enamels, alcohol palettes, epoxy, UV resin, acrylic gloss varnish (crack/
delaminate on flexing organs), petroleum jelly / mineral oil / glycerin / KY as "wet" finish (`materials.md` §1.5–1.6).

---

## 2. Blood system

### 2.1 Physics rules (apply to every drop)
1. **Gravity:** runs go **floor-ward**, straight on vertical faces, deflect around bolt heads/edges, stop and
   **bead/pool at the first horizontal ledge, seam or underside lip**. Paint every run with the board **upright on the
   wall or propped vertical** — never flat on the bench.
2. **Centrifugal spatter:** from a rotating gear, drops leave the **rim tangentially** in the direction of rotation.
   Spatter lands on surfaces *beside/beyond* the gear, never on the gear's own tooth flanks. Drops elongate along the
   flight path with the **tail pointing back toward the source**; density falls off with distance (dense 0–40 mm,
   sparse to ~120 mm).
3. **Age:** old = black-brown, matte, cracked, thin-edged stains; mid = brick/brown-red; fresh = translucent red,
   glossy. Proportion **~80 % matte dried, ~20 % selective wet** (`materials.md` §3.3).
4. **Contact surfaces clean** (`GEARMAP.md` §6.2): meshing tooth flanks, shaft bores, bearing seats, worm thread,
   chain and sprocket teeth, eyeball surfaces, lid travel paths, ribcage sliding joints, clamp/servo horns.
   Moving machines fling blood *off* these — a clean contact band on a bloody gear is the realism tell.
5. **Wiped/handled** zones are cleaner smears: service screws, the valve wheel rim, the plaque edge.

### 2.2 Recipes (from `materials.md` §3; do not use syrup/food blood — mould + insects in Brisbane)
**B1 — Matte dried blood (rigid surfaces: PLA, MDF, steel)** — Kmart acrylics (MAT-A6)

| Variant | Crimson : burnt umber : black (by drops) | Water | Use |
|---|---|---|---|
| B1-base (research ratio) | **4 : 2 : 1** | — | mid-age stains |
| B1-run | 4 : 2 : 1 | + 1 part per 1 part paint | gravity runs |
| B1-spatter | 4 : 2 : 1 | + 1.5 parts per 1 part paint | flicked spatter |
| B1-old (derived, test) | 2 : 3 : 2 | none | black-brown crust/pools |
| B1-pool | 4 : 2 : 1 undiluted, thick | none | pools in seams |

Touch-dry **15–30 min**, full dry **24 h** (UNVERIFIED for Anko; thick pools longer). **Cracked old blood
(PLAUSIBLE — TEST FIRST):** standard craft-crackle — brush PVA glue (FAB-U5, UNVERIFIED), wait until tacky
(~10–20 min), paint B1-old over it in one stroke, dry with hairdryer warm; cracks open as it shrinks.

**B2 — Wet-gloss fresh blood (rigid, static surfaces only)** — Tamiya X-27 Clear Red (MAT-A7)
1. Lay B1-base underneath first (X-27 is translucent; on its own it looks like candy).
2. Apply X-27 straight; for darker fresh, add **1 drop black acrylic per ~2 mL** X-27 (PLAUSIBLE; test).
3. Build **2–3 coats, 30 min apart** (UNVERIFIED), dome it on the last coat. Cure **24 h**.
4. Optional thick clots: Reeves Gloss Gel Medium (MAT-B:Reeves) + B1-base 3 : 1, dabbed, cures glossy (static only).

**B3 — Flexible silicone blood (on silicone organs/flesh)** — acetoxy caulk + oil paint
| | Fresh (B3-F) | Old (B3-O) |
|---|---|---|
| Selleys Clear Glass Silicone (MAT-A3) | 10 mL | 10 mL |
| Turpentine (MAT-A4) | 10 mL (1 : 1, thicker/glossier) | 15 mL (1.5 : 1) |
| Alizarin crimson / crimson oil | pea (~0.5 mL) | ½ pea |
| Burnt umber oil | ¼ pea | ½ pea |
| Black oil | toothpick tip | 2 tips |
| Finish | leave glossy | after 24 h dust with cornflour (FAB-U4) to kill gloss |

(`materials.md` §3.2 base recipe; ratios are W19's starting points — **TEST FIRST** with G4.)

> **`TEST FIRST` — G5 Blood board:** on a scrap printed plate + offcut of silicone, mounted **vertical**: do one run of
> each B1 variant, one X-27 spot, one B3-F and B3-O, one spatter arc. Leave **48 h** in the room where the piece will
> hang (humidity). PASS = nothing tacky, no colour bleed into the matte clear (MAT-A10) mist applied over B1, B3 still
> flexes. Photograph it — it becomes the colour reference for the real board.

### 2.3 Application order (whole board)
Prerequisites: all parts base-finished (§3, §5), board assembled, **gear trains run in 2 h** (so you know rotation
directions — mark each gear with a chalk/masking-tape arrow), fluid loop leak-tested per `HYDRAULICS.md` (24 h dyed
water + proof test) **before** any blood near tubes.

1. **Mask** contact surfaces: tooth flanks (low-tack tape or a strip of baking paper wedged in the mesh), bores, eyes,
   radar window (§7.4), plaque engraving, fluid barbs.
2. **Board upright** (on wall or leaning ≥ 80°).
3. **Pass 1 — oldest:** B1-old pools in seams and on ledges; crackle crusts at staples and throat plate.
4. **Pass 2 — mid-age runs:** B1-run from each source down to its pool. Load a round brush, touch the source, let
   gravity do the run; nudge with a drinking straw blow if it stalls.
5. **Pass 3 — spatter:** B1-spatter. Hold a card edge tangent to the gear rim, aligned with its rotation arrow; flick an
   old toothbrush across the card so drops leave along the tangent. **Real-physics option (PLAUSIBLE, test on
   G5):** dab 3–4 drops on the gear *web* near the rim, spin the gear by hand fast (fingers on the hub) with a
   cardboard shield blocking unwanted directions.
6. Dry **24 h**; mist **1 light coat** of matte clear (MAT-A10) over rigid B1 areas only (not silicone, not teeth).
7. **Pass 4 — fresh:** B2 on rigid jam sites; B3-F on flesh at jam sites; B3-O on organs.
8. **Pass 5 — de-blood:** remove masks; wipe any contact surface with turps-damp cotton bud (B1/B3) or water (wet B1).
9. Run the full machine 30 min; inspect for paint on teeth, rubbing, squeaks. Re-clean.

### 2.4 Blood map (board coordinates, mm)
| ID | Site | Source → run → pool | Age | Recipe |
|---|---|---|---|---|
| BL-1 | **STATIC_01 jammed gear (255,215)** beside heart | wet clots at flesh/tooth junctions; runs 40–50 mm FW to the nearest ribcage rail/ledge; drip off it, pool at next ledge | **fresh** core, mid runs | B2 + B3-F, B1-run, B1-pool |
| BL-2 | **STATIC_02 jammed gear (720,215)** | fresh at stripped teeth; 2 runs 40–60 mm FW; no spatter (static gear) | fresh/mid | B2 + B3-F, B1-run |
| BL-3 | **Crossed-out eye (110,470)** X cuts + staples | old crust at each staple puncture; 2–3 thin runs 30–60 mm FW from the floor-ward ends of the cuts; pool on the nearest layer-plate edge (or soak into flesh patch P-c if it lies FW of the eye once conflict #7 is resolved) | **old** (rejected long ago) | B1-old crackle, B1-run |
| BL-4 | **Throat (855,140)** plated shut | old dark rings around plate rivets; one tear-line of mid blood 60–80 mm FW from the plate seam; pool at first ledge | old/mid | B1-old, B1-run, B1-pool |
| BL-5 | **Trachea tear (760,230)** | dried dark blood at both torn ends, short runs down 15–30 mm | old | B1-old |
| BL-6 | **Throat branch valve (770,300)** | almost clean (administrative act) — a single old dried drip from the valve stem, wiped rim | old | B1-old, wipe |
| BL-7 | **Heart (190,240)** | organ itself glossy but not bloody; B3-O at the base vessels where they turn into pipes; apex drip FW → pool on the lowest rib mount | mid | B3-O, B1-pool |
| BL-8 | **Escapement (280,310)** + escapement (330,230) | spatter arcs tangential from escape wheel rim, heaviest toward the heart side; anchor pallets **clean** | mid | B1-spatter |
| BL-9 | **M1 big drive (300,430) + (190,360) cluster** | spatter arcs onto board between gears; no gear-tooth paint | mid/old | B1-spatter |
| BL-10 | **Cam-tapper (596.7,182.1) on flesh patch** | small fresh wet spot exactly where the follower taps flesh (bruise + B3-F); follower tip itself **clean** | fresh | B3-F |
| BL-11 | **Supply main flange collars (y≈365)** | drips from the floor-side of 2–3 collars only (not all), runs 40–60 mm FW | mid | B1-run |
| BL-12 | **Lower-right flesh patch (600–700, 440–545)** | seepage pooled at the patch's lower margin | mid | B3-O |
| BL-13 | **Frame inner bottom rail** (floor-side lip) | 3–4 small pools where runs end; smeared one wiped | old | B1-pool |
| BL-14 | **Chain run (665,58)→(801,68)** | chain and sprockets **clean**; thin spatter band on board directly below/beside run | mid | B1-spatter |

**Zero-blood zones:** dominant eye and lids (370,140); hidden eye aperture (440,330); radar keep-out (§7.4); plaque
lettering (600–755, 568–594) — grime only; all moving tooth flanks.

---

## 3. Rust & metal weathering

### 3.1 Printed gear metalisation (graphite gunmetal)
Print gears in **matte black/dark-grey PLA or PETG** so bare flanks already read as dark steel (`materials.md` §7.1).

1. **Mask** tooth flanks (wrap strip of low-tack tape around the tooth band, or press the gear teeth into a ring of
   Blu-Tack — UNVERIFIED) and plug bores with a cotton bud.
2. Mist **1 thin coat** Rust-Oleum Ultra Matt Black (MAT-A9) on webs/hubs/rims only, 20 cm distance. Dry **1 h**
   (UNVERIFIED; per can).
3. Buff **Pressol graphite** (MAT-A8) onto hubs, spokes and raised rims with a gloved fingertip or microfibre; a
   salt-grain amount per gear. Blow off loose dust **outdoors**.
4. **Seal** with 1 mist of matte clear (MAT-A10) to lock graphite (dulls to gunmetal — desired).
5. Hero gears (near heart, REV4 occluder): optional dry-brush of Rub 'n Buff (MAT-B) on rim edges.
6. Remove masks; tooth flanks stay **bare plastic**.

**Never:** loose graphite on meshing teeth; graphite within **100 mm of the radar** (457,80) or any open electronics
(conductive dust); thick primer/metallic paint on flanks (`materials.md` §7.1).

**Lubrication (after all paint cures):** thin film of Super Lube PTFE grease (mechanical.md, Amazon AU A$29.38,
https://www.amazon.com.au/Super-Lube-Synthetic-Syncolon-Lubricant/dp/B000XBH9HI) or CRC 808 silicone spray
(mechanical.md, Bunnings A$13.38, https://www.bunnings.com.au/crc-280g-380ml-808-silicone-permastraw_p0421648) on
flanks, worm thread, bores. **Never** petroleum oil/WD-40 (`GEARMAP.md` §6.1). Silicone spray contaminates paint
adhesion — **lubricate last**, mask organs and painted areas from overspray.

### 3.2 Real rust on steel staples & steel brackets (`materials.md` §4.1)
Quantities for **15 staples** (crossed-out eye needs ~8–10 + spares) from Paslode 12 × 2.0 mm galvanised (MAT-A15).

1. **Degrease:** dish soap + warm water, rinse, dry.
2. **Strip zinc:** submerge in **100 mL white vinegar** (MAT-A16) in a glass jar, **12–24 h**, until bubbling stops.
   Rinse, dry. *(Galvanised zinc does not rust; this step is required.)*
3. **Rust bath:** shallow glass dish: **80 mL 3 % H₂O₂** (MAT-A17) + **20 mL vinegar** + **1 level tsp (~5 g)
   table salt** (4 : 1 + 1 tsp/100 mL). Stir to dissolve.
4. Immerse **15–60 min** until orange-red bloom. Lift out, dry on paper towel in air (oxygen darkens the rust).
5. For heavy crusty scale: repeat 15-min dip, air-dry again (`materials.md`).
6. **Halt:** dab (don't rub) dry; hairdryer **5 min**.
7. **Seal:** 2 light mists matte clear (MAT-A10), **15 min apart** (UNVERIFIED; per can), dry **24 h**. Unsealed rust
   sheds orange dust onto silicone.

Safety: eye protection; ventilate; do not seal the jar during the vinegar strip (hydrogen gas from zinc). Never
substitute hydrochloric/muriatic acid (beginner-unsafe, `materials.md`).

> **`TEST FIRST` — G6:** run 3 staples first. PASS = even rust colour after seal, no orange transfer onto a white
> tissue rubbed firmly.

**Staple fitting into the crossed-out eye (PLAUSIBLE):** the "X cuts" are sculpted into the printed eye shell/lid
area, not the eyeball. Bend staples with pliers to span the cut (legs 3–4 mm), push legs into pre-drilled Ø1.0 mm
holes in the printed part (drill by hand pin-vice — UNVERIFIED tool), lock with a dot of acetoxy caulk. Then BL-3.

### 3.3 Printed "metal" brackets, flange collars, plates (cannot rust)
1. Base: matte black (MAT-A9), graphite buff edges (as §3.1).
2. Rust: Dirty Down Rust Effect (MAT-B, A$12.99) stippled in recesses and at bolt heads; or lean — Kmart acrylic
   burnt sienna + orange + umber stippled with sponge, thin black wash over.
3. Seal matte (MAT-A10).

### 3.4 Grime in recesses
1. Wash: Kmart black + burnt umber 1 : 1, **+ 4 parts water**, + 1 drop dish soap (breaks surface tension).
2. Flood recesses (around bolt heads, bearing carriers, between layer plates, chain run board), wipe high points with
   a damp rag within 1–2 min. Dry 1 h; repeat to deepen.
3. Near radar and eyes: none.

### 3.5 Wear polish on meshing surfaces
Real metal wears bright where it contacts. On printed parts:
1. After run-in, tooth flanks show a slight sheen on their own — leave it.
2. Optional: rub a **pencil-lead-thin** line of graphite (pencil or graphite on a cotton bud) on **tooth tips only**
   of hero gears, then **wipe flanks clean** so nothing enters the mesh. Tip graphite = polished steel highlight.
3. On static gears (STATIC_01/02): polish the stripped tooth stumps with graphite for "metal sheared here" brightness.

---

## 4. Flesh patches

### 4.1 Over jammed gears (STATIC_01 (255,215), STATIC_02 (720,215))
1. Base-finish the jammed gear (§3.1) and the **3 stripped teeth** (polish stumps §3.5) before any flesh.
2. **Pack:** tear ADIPOSE-B sheet (§1.6) into 10–20 mm pieces; press into tooth gaps on ~⅓–½ of the circumference,
   bonding with acetoxy caulk (MAT-A3) — 1 bead per gap. Cure **24 h**.
3. **Overgrow:** lay an ADIPOSE-A sheet over the packed arc, draping onto board/neighbouring static parts; bond with
   caulk at the edges only so the centre bulges. Cure 24 h.
4. Colour (§1.8 adipose sequence), then BL-1/BL-2.

### 4.2 Tooth-to-tooth bridges / flesh webs (`materials.md` §1.3)
1. Pipe a bead of **undiluted** acetoxy caulk tooth-to-tooth or structure-to-structure (span ≤ ~20 mm, UNVERIFIED max).
2. Pull a thin film between them with a wet (soapy) finger or paddle-pop: the soapy water stops it sticking to you.
3. For a longer web, lay a strip of **tissue/cheesecloth** (FAB-U6, UNVERIFIED) as a scrim and soak it with thinned
   caulk (1 : 0.5 turps) — PLAUSIBLE; test on G5 board.
4. Cure **24 h**, then tint thinly (§1.8 adipose).
5. **Only on static parts.** A web between a moving and a static part tears and jams the train.

### 4.3 Patch zones (from `LAYOUT.md`)
| Zone | Box (x, y) | Notes |
|---|---|---|
| P-a top-centre | (330–415, 60–160) — **trimmed from 450** for radar keep-out | twitch cable (480,300)→edge pulls it |
| P-b lower-right | (600–700, 440–545) | cam-tapper taps it |
| P-c bottom-left | (70–180, 510–595) | near crossed-out eye |
| Heart webs | heart ↔ ratchet ↔ STATIC_01 | static anchors only; nothing on rib sliding joints |

Patches over **moving** gear areas must sit on a printed standoff/cover plate ≥ 3 mm clear of the gear face.

### 4.4 Wet-gloss sealing
1. Final clear glaze: acetoxy caulk + turps **1 : 1**, no pigment, brushed on **crests, seams, jam-site flesh** only.
2. Cure 24 h. Dust **matte** areas lightly with cornflour on a dry brush (`materials.md` §1.6) for wet-vs-matte
   contrast; leave glazed crests un-powdered.
3. Expect slight dust grab for the first days; the recessed frame helps.

---

## 5. Frame finishing (Kmart foil-MDF frame)

The "wood" is printed paper/foil over MDF — stain cannot penetrate (`AGENTS.md`, `materials.md` §5).

> **`TEST FIRST` — G7 Frame stain (do this first in the build: it needs 48–72 h per coat):**
> On the **rear edge** of the frame (or a hidden 50 mm length): full scuff → gel stain → wipe → cure → matte clear →
> marker test (§8.4). Score after 72 h with a fingernail and a strip of masking tape pressed and ripped off.
> PASS = no lifting. FAIL → use the acrylic fallback (§5.2) or the black frame.

### 5.1 Gel stain (Bondall Monocel Antique Walnut, MAT-A14)
1. Remove backing/perspex (perspex discarded). Clean with warm soapy water, dry 1 h.
2. Degrease with methylated spirits or IPA on a lint-free cloth (FAB-U3, UNVERIFIED listing).
3. **Micro-scuff** with 600 grit (MAT-A12) or grey Scotch-Brite — light strokes **along the grain print**; stop when
   gloss is dull. **Do not sand through the foil** (thin; MDF fuzz shows instantly). Go even lighter on edges/corners.
4. Tack off dust with a slightly damp cloth, dry 30 min.
5. Stir stain; apply an **ultra-thin** coat with a rag along the length of each rail, **one rail at a time**.
6. **Wipe back** after **3–5 min** (UNVERIFIED) with a clean rag along the grain — leave more in corners/mitres.
7. Cure **48–72 h** in Brisbane humidity (`materials.md`). Must not be tacky.
8. Second coat only if darker needed, same method, another 48–72 h.
9. Seal: **2 light mists** Rust-Oleum Clear Ultra Matt (MAT-A10), 15 min apart (UNVERIFIED), dry 24 h.

### 5.2 Lean fallback (acrylic glaze)
Kmart burnt umber + black **3 : 1 + 2 parts water**, brushed thin and wiped along the grain while wet; 2–3 layers,
1 h between; seal as above (`materials.md` §5).

### 5.3 Aging edges
1. Before sealing: very lightly darken mitres and the **bottom rail** with an extra wipe of stain (grime collects low).
2. After sealing: grime wash (§3.4) in the inner lip; BL-13 pools on inner bottom rail only.
3. Do **not** distress by sanding/denting (exposes MDF). "Handled" wear: rub a fingertip of graphite on the outer top
   corners, then re-mist matte clear.
4. Rear printed depth extension: matte black (MAT-A9), no weathering (not visible).

---

## 6. Eyes

Geometry: W7 Ø24 mm printed eyeball, Ø11 × 1.8 mm iris well (`cad/eyes`). Iris art: `assets/iris/` (5 variants).
Per conflict #1, each iris is **printed at Ø10.0 mm** and capped by a **10 mm glass dome cabochon** (FAB-3).

### 6.1 Eyeball base & sclera
1. Sand eyeball 400 → 800 (MAT-A12) (`EYES.md`).
2. Prime/paint **off-white/ivory**: Kmart white + tiny yellow ochre + tiny burnt umber (≈ 20 : 1 : ½). Pure white looks
   fake. 2 thin coats, 30 min between.
3. **Sclera tint:** thin wash of crimson + white (pinkish) concentrated toward the corners (left/right of iris), dry.
4. **Bloodshot veins:** crimson thinned 1 : 1 with water on a 000 liner brush (FAB-U7, UNVERIFIED); veins start at the
   corners and branch toward the iris, never touch it. Dominant: 4–6 fine veins. REV4: more, browner. Crossed-out:
   heavy, plus a dark B1-old stain at the lower edge. Hidden: very few (it's protected).
5. Dry 1 h.

### 6.2 Iris print behind cabochon
1. Print each `assets/iris/*.png` at **exactly 10.0 mm diameter** on photo paper, laser or inkjet (gloss) — use a
   document with the image placed at 10 mm; print a ruler line beside it to verify scale with calipers.
2. Cut out with a 10 mm punch or sharp scissors.
3. Seal inkjet prints first: 1 light mist matte clear (MAT-A10) to stop ink bleeding into the glue, dry 30 min.
4. Glue the print **face-up to the flat back of the cabochon** with a thin, bubble-free layer of clear glue
   (PVA dries clear; Mod Podge-type — FAB-U5, UNVERIFIED). Press out bubbles from centre outward, dry **2 h**.
5. Paint the back of the print black (blocks sclera paint showing through).
6. Seat the cabochon in the 11 mm well on a ring of acetoxy caulk; the 0.5 mm gap reads as the dark limbal ring —
   fill it with black/umber acrylic. Dome should stand **~1–2.5 mm proud** (real corneal bulge); measure — the 10 mm
   cabochon's height is UNVERIFIED (the 12 mm version is listed 4 mm thick).

> **`TEST FIRST` — G8:** make one complete eye. View it at 1.5 m under room light: PASS = reads as an eye, not a
> sticker. Check the cabochon clears the lid skin and REV4 occluder sweep.

### 6.3 Per-eye treatments
| Eye | Position | Treatment |
|---|---|---|
| Dominant | (370,140) | iris `dominant`; glass cornea; **no marker note**; lids §1.7; tear-line of clear acetoxy gloss at lower lid margin |
| REV4 | (795,330) | iris `rev4`; **clouding:** 1 mist matte clear on the cabochon, then thin white + touch yellow wash stippled, wiped off centre; build 2–3 times until pupil is dim but visible (`EYES.md`). Test on a spare cabochon. |
| Crossed-out | (110,470) | iris `crossed`; X cuts + rusted staples (§3.2); B1-old crust; glossy B2 only *inside* one cut |
| Trapped | (505,360) | iris `trapped`; grime wash around socket; no bloodshot (dim, in shade) |
| Hidden | (440,330) | iris `hidden`; cleanest, wettest eye (it hides); optional variant: 25 mm cabochon (MAT-A19) as full-front face with a 10 mm iris printed centred on a 25 mm off-white sclera disc — only if the hidden-eye mechanism is rebuilt around it |

The reborn acrylic eyes (MAT-A18) are an alternative for dominant/crossed-out, but their fit to the W7 gimbal is
UNVERIFIED; this manual assumes the printed eyeball.

### 6.4 Eye lubrication
Silicone/PTFE grease only at gimbal pivots, wiped off visible surfaces (`EYES.md`). Nothing on lid skin.

---

## 7. Final assembly surface pass

### 7.1 Order
1. Frame finished (§5) and sealed ≥ 24 h.
2. Board, layer plates, gear field installed and run-in (§2.3 prerequisites). Fluid loop leak-tested.
3. Organs mounted (heart, lungs, throat); eyes fitted; staples in.
4. Transition zones (§7.2) → tube wetness (§7.3) → blood passes (§2.3) → final grime (§7.5).
5. Lubricate (§3.1) last. Run 2 h burn-in in every behaviour state; re-inspect.

### 7.2 Flesh-to-metal transition zones
1. Where an organ meets a pipe, bracket or rib mount: lay a **5–15 mm feathered collar** of ADIPOSE-A sheet or caulk,
   tinted, overlapping both. The tissue should look like it is *being pulled into* the hardware.
2. Clamp/barb transitions on vessels: grime wash + B1-old ring at the jubilee clip, bright clean metal on the clip
   screw (it gets serviced).
3. **Ribcage:** ribs arch over the heart with **3–6 mm clearance** (`LAYOUT.md`) — **no flesh bridging rib→heart**; it
   would block the tightening motion. Rib mounts on backplate get grime + small old blood.
4. Throat plate: ISCHAEMIC tissue squeezed out under the plate edge (caulk + tinted), rivets rusted (§3.3).

### 7.3 Tube wetness
1. Silicone organic vessels (4 mm ID): brush §4.4 clear glaze on the outside for a wet sheen, thin, 24 h cure.
   Leave a few short lengths matte (dried crust B3-O) for variety.
2. Rigid acrylic mains (12 mm OD): **no paint, no solvent** — the clear pipe and pulsing fluid are the effect. Turps and
   acetoxy fumes near acrylic risk crazing (UNVERIFIED; IPA is known to craze acrylic per `fluids.md`). Mask mains
   with paper during spraying.
3. Drip-gutters and reservoir: matte black, no blood (a real leak must be visible as a leak).

### 7.4 Do NOT touch
| Area | Rule |
|---|---|
| **Radar window** — sensor behind board at **(457,80)** | **Ø70 mm keep-out circle** on every layer in front of it: no silicone, no metal/graphite/metallic paint, no blood, no flesh, no marker. Only the plain board/front cover material proven by test. The exact cover material compatibility is UNVERIFIED (`electronics.md`). |
| Gear tooth flanks, bores, bearing seats | bare + lubricated only |
| Worm thread, chain links, sprockets | bare + lubricated |
| Eyeball surfaces & lid travel envelope | no blood/gloss/caulk beyond §6 |
| Ribcage sliding/rotating joints, servo horns, clamp jaws | grime only, no flesh/blood |
| Lung inflation envelope | nothing rigid within 18 mm in front |
| Fluid barbs, clips, fill/drain ports | clean (service + leak spotting) |
| Rigid acrylic mains | no paint/solvent |
| Plaque lettering "STOP TALKING" | readable; grime in engraving only |

> **`TEST FIRST` — G9 Radar after finishing:** with all front layers and finishes fitted, re-run the radar position
> test (walk 0.5–3 m, left/centre/right). PASS = same tracking as before finishing. FAIL → strip anything in the keep-out.

### 7.5 Final grime pass
1. §3.4 wash, very dilute (1 : 8 water), dabbed into: layer-plate edges, between flange collars, around bearing
   carriers, frame inner lip, rear of dark inlets (440,330), (880,300), (490,120), (200,540).
2. Unify: a single very thin matte clear mist over rigid areas (masking eyes, organs, tubes, radar window, teeth).
3. Step back 3 m: if anything reads as a single colour, add age variation, not more blood.

---

## 8. Maker-notes placement guide

Wording of any non-technical line is **NOT decided** (`AGENTS.md`). Slots below give placement and style; text in
`[brackets]` is a placeholder.

### 8.1 Style rules
1. One hand: block capitals, single stroke, **3–6 mm cap height**, slight baseline drift, no decoration.
2. Content is clinical: revision numbers, dimensions in mm with Ø, arrows, tallies, ticks/crosses. At most **1–2**
   "harder" lines anywhere on the piece.
3. Black marker on bare/rusted/light metal; **white** marker on dark gunmetal/black plastic.
4. Arrows: single line, open "V" head, pointing at an empty hole/mount.
5. Notes go on metal/plastic only — **never on silicone** (won't bond; heart surgical lines are paint, §1.8).
6. Notes are written **before** the final matte clear (§7.5 step 2) and then lightly grimed so they look old.
   The newest eye has **no** notes.

### 8.2 Positions
| ID | Content (placeholder) | Position | Substrate |
|---|---|---|---|
| MN-1 | `V1` | heart rib strut, ribcage zone (130–260, 170–320), on the visible strut face (exact point per ribcage CAD, W15) | gunmetal → white |
| MN-2 | dimension e.g. `Ø[x]` + arrow to empty rib mount | (130,160) heart-area drill note | backplate |
| MN-3 | dashed marker lines showing planned ribs | between empty rib mounts, ribcage zone | backplate |
| MN-4 | `REV 4` | REV4 eye bezel/bracket, FW side of eye (795,330) | gunmetal → white |
| MN-5 | `REV[n]` struck through | crossed-out eye bracket, FW side of eye (110,470) | rusted plate → black |
| MN-6 | tally marks | (470,420) | plate |
| MN-7 | `v2?` | (230,540) | plate |
| MN-8 | `REV2` on flange collars (`fluids.md`) | 1–2 collars on mains y≈365 | gunmetal → white |
| MN-9 | tick/cross by the throat valve | (770,300) | plate |
| MN-10 | [hard line 1 — TBD] | Orchestrator/user to place | — |

Nothing within the radar keep-out (§7.4) or on the dominant eye module.

### 8.3 Marker products (verified 2026-12-16, Officeworks — see §10)
- Black: **POSCA PC-3M Black** (FAB-1, A$6.50).
- White: **Uni PX-20 White** (FAB-2, A$7.00).
POSCA is water-based; PX-20 is sold as a paint marker (oil-based per manufacturer — UNVERIFIED on the listing page).

### 8.4 `TEST FIRST` — G10 Marker vs clear coat
1. Write a test word with each marker on: graphite-sealed black PLA, rust-effect PLA, rusted steel, gel-stained frame
   rear edge.
2. Dry **24 h**.
3. Mist **one** light coat Rust-Oleum Clear Ultra Matt (MAT-A10). Aerosol solvent can reactivate marker ink.
4. PASS = no feathering/bleed, line still crisp after 24 h and a fingernail scratch. FAIL → seal the marker first with
   a *very* light dust coat from 40 cm, then the normal coat; or switch marker.

---

## 9. Master timeline (critical path)
| Day | Task | Waits |
|---|---|---|
| 1 | G7 frame test stain; G1 inhibition test; G6 staple vinegar strip | 48–72 h / 4 h / 12–24 h |
| 2 | G6 rust bath + seal; mould sanding/priming | 24 h |
| 3 | G4/G5 paint & blood test boards; real frame coat 1 | 48 h / 48–72 h |
| 4–6 | Cast lungs (G2), heart, flesh sheets, eyelid sheet | overnight each |
| 6–7 | Gear metalisation; eyes (G8); frame seal | 24 h |
| 8 | Assembly, run-in, leak test (per `HYDRAULICS.md`) | 24 h |
| 9–10 | Flesh patches, transitions, blood passes 1–5 | 24 h between |
| 11 | Maker notes (G10), final grime, lube, G9 radar, burn-in | — |

---

## 10. Hierarchical shopping / usage list
Prices AUD inc. GST, ex-shipping. MAT lines verified in `research/materials.md` on 2026-12-16 (re-check before buying).
Brisbane click-and-collect at Bunnings/Kmart/Officeworks/Woolworths/Chemist Warehouse/Supercheap is $0; Rowe ships
nationally (~$15–25 DG freight, UNVERIFIED); Barnes pigments/silicones are dangerous goods — pickup at Biggera Waters
avoids DG freight (`materials.md`).

**A. Silicone & casting**
- MAT-A1 Ecoflex 00-30 0.91 kg — A$65.78 — https://roweadvanced.com.au/smooth-on-products — all organs (§1)
- MAT-A2 Barnes silicone pigment — A$22.00 — https://www.barnes.com.au/product-category/moulding/silicone-rubber/additives-pigments/ — intrinsic colour (§1.3) *(lean: drop)*
- MAT-A11 Polycraft Primer Filler — A$21.99 — https://www.supercheapauto.com.au/paint-panel/paint-panel-preparation/primer — moulds (§1.2) *(lean: drop)*
- MAT-A13 Timbermate 250 g — A$10.29 — https://www.bunnings.com.au/timbermate-250g-white-wood-filler_p1560677 — mould seams *(lean: drop)*
- MAT-A12 Rocket 400/600 wet & dry — A$7.29 — https://www.bunnings.com.au/rocket-400-600-wet-dry-sanding-sheets-6-pack_p0528064 — moulds, frame scuff, eyes
- MAT-B Ease Release 200 — A$28.92 — https://roweadvanced.com.au/ease-release-200 — optional (lean: petroleum jelly + turps)
- MAT-B Sil-Poxy 14 g — A$34.65 — https://roweadvanced.com.au/sil-poxy — optional repairs/eyelids

**B. Silicone paint, flexible blood, wet gloss, flesh webs**
- MAT-A3 Selleys Clear Glass Silicone 310 g — A$18.40 — https://www.bunnings.com.au/selleys-310g-clear-glass-silicone-sealant_p1234951 — §1.8, B3, §4
- MAT-A4 Diggers Low Odour Turpentine 1 L — A$18.35 — https://www.bunnings.com.au/diggers-1l-low-odour-turpentine_p1670043 — thinner, release, clean-up
- MAT-A5 Royal & Langnickel oil paints 15 pc — A$8.00 — https://www.officeworks.com.au/shop/officeworks/p/royal-langnickel-essentials-oil-paint-set-15-piece-da65604 — pigments for §1.8/B3

**C. Rigid blood, washes**
- MAT-A6 Kmart/Anko acrylic set 12 pk — A$8.00 — https://www.kmart.com.au/product/12-pack-acrylic-paint-set-43717972/ — B1, grime, sclera, frame fallback
- MAT-A7 Tamiya X-27 Clear Red 10 mL — A$3.99 — https://hobbytechtoys.com.au/products/tamiya-x-27-acrylic-clear-red — B2 (buy 2 if many jam sites)
- MAT-B Reeves Gloss Gel Medium 200 mL — A$19.00 — https://www.officeworks.com.au/shop/officeworks/p/reeves-gloss-gel-medium-200ml-ja0357930 — optional clots

**D. Metal & rust**
- MAT-A8 Pressol graphite 50 g — A$7.80 — https://www.bunnings.com.au/pressol-50g-graphite-powder_p5810046 — §3.1, §3.5
- MAT-A9 Rust-Oleum Ultra Matt Black 340 g — A$19.78 — https://www.bunnings.com.au/rust-oleum-340g-2x-ultra-cover-ultra-matt-black-spray-paint_p0197886 — gear base, extension, brackets
- MAT-A10 Rust-Oleum Clear Ultra Matt 340 g — A$20.23 — https://www.bunnings.com.au/rust-oleum-340g-clear-ultra-matt-chalked-protective-top-coat_p8910967 — every seal step (likely need 2 cans for the full board, UNVERIFIED coverage)
- MAT-A15 Paslode galv. staples 12 × 2.0 mm — A$6.10 — https://www.bunnings.com.au/paslode-12-x-2-0mm-100g-galvanised-staple-nail-130-pack_p2360409
- MAT-A16 Woolworths white vinegar 2 L — A$1.80 — https://www.woolworths.com.au/shop/productdetails/94706/woolworths-essentials-white-vinegar
- MAT-A17 Gold Cross H₂O₂ 3 % 100 mL — A$5.49 — https://www.chemistwarehouse.com.au/buy/5439/hydrogen-peroxide-3-100ml
- MAT-B Dirty Down Rust Effect 25 mL — A$12.99 — https://www.rnrhobbies.com.au/products/dirty-down-rust-effect-25ml — printed brackets (lean: acrylic)
- MAT-B Rub 'n Buff Silver Leaf — A$15.48 — https://artworxartsupplies.com.au/product/silver-15ml-rub-n-buff — optional hero gears

**E. Frame**
- MAT-A14 Bondall Monocel Gel Stain Antique Walnut 250 mL — A$23.47 — https://www.bunnings.com.au/bondall-250ml-antique-walnut-monocel-wipe-on-gel-stain_p0938643 *(lean: acrylic glaze)*

**F. Eyes**
- **FAB-3** Beads on Kelly Street clear glass 10 mm round dome, 100 pcs — **A$4.76** sale (reg A$5.95), verified
  2026-12-16 on the 12 mm product page's related list; shipping "calculated at checkout". Product URL not captured:
  search https://beadsonkellystreet.com.au/search?q=cabochon+12mm (UNVERIFIED direct link). Sibling verified:
  **12 mm dome 100 pcs A$5.56** sale (reg A$6.95), "Thickness: 4mm", 8 in stock —
  https://beadsonkellystreet.com.au/products/cabochon-glass-clear-12mm-round-dome-100pcs (fits only if the W7 iris well
  is widened to ~12.4 mm).
- MAT-A19 25 mm cabochons 10 pcs — A$3.16 — https://beadsonkellystreet.com.au/products/cabochon-glass-clear-25mm-round-dome-10pcs — optional hidden-eye variant
- MAT-A18 24 mm acrylic reborn eyes — A$13.20 — https://aussierebornsupplies.com.au/products/24mm-blue-grey-large-pupil-round-acrylic-eyes-reborn-baby-doll-making-supplies — optional, fit UNVERIFIED

**G. Maker notes** (verified 2026-12-16, Officeworks; free metro delivery over A$65 shown on site)
- **FAB-1** POSCA PC-3M Paint Marker Black — **A$6.50** — https://www.officeworks.com.au/shop/officeworks/p/posca-pc-3m-paint-marker-black-mipc3mbk
- **FAB-2** Uni PX-20 Paint Marker White — **A$7.00** — https://www.officeworks.com.au/shop/officeworks/p/uni-px-20-paint-marker-white-mipx20we
- Alternatives seen in the same search: POSCA PC-1M White A$5.00, POSCA PC-5M Black A$6.00 —
  https://www.officeworks.com.au/shop/officeworks/search?q=paint%20marker

**H. Lubricants** (from `research/mechanical.md`)
- Super Lube 21030 PTFE grease 90 mL — A$29.38 — https://www.amazon.com.au/Super-Lube-Synthetic-Syncolon-Lubricant/dp/B000XBH9HI
- or CRC 808 silicone spray — A$13.38 — https://www.bunnings.com.au/crc-280g-380ml-808-silicone-permastraw_p0421648

**U. Household / consumables — ALL UNVERIFIED (no listing checked; Bunnings blocked automated checks today)**
- FAB-U1 nitrile gloves (not latex) · FAB-U2 0.1 g kitchen scale (+0.01 g jeweller's scale) · FAB-U3 IPA 99 % or
  methylated spirits · FAB-U4 cornflour · FAB-U5 PVA glue · FAB-U6 cheesecloth/tissue · FAB-U7 000 liner brush, chip
  brushes, makeup sponges, old toothbrush · graduated cups, paddle-pop sticks, cotton buds, low-tack tape, petroleum
  jelly, dish soap, table salt.

**Budget note:** MAT Table A full stack = A$285.12; lean cut ≈ A$174.39 (`materials.md`). W19 adds FAB-1/2/3 =
**A$18.26** plus unpriced household items. This sits on top of the already-over-envelope full-build budget
(`docs/BUDGET.md`) — Orchestrator/user decision.
