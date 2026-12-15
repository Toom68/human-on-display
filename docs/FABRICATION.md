# HUMAN ON DISPLAY — FABRICATION & FINISHING MANUAL (W19)

**What this is:** the hands-on procedure book that turns printed PLA/PETG, cast silicone and steel into wet, rusted,
flesh-gunked machinery. Every step has quantities, times, a `TEST FIRST` gate where failure is expensive, and a
failure/recovery note.

**Sources:** `research/materials.md` (primary — BOM lines cited as **MAT-A#** = Table A row #, **MAT-B:name** = Table B
optional row), `docs/DESIGN_PROPOSAL.md`, `docs/LAYOUT.md`, `cad/gears/GEARMAP.md` §4/§6, `cad/eyes/EYES.md`,
`cad/pneumatics/PNEUMATICS.md`, `cad/hydraulics/HYDRAULICS.md`, `research/electronics.md`, `research/mechanical.md`.
New listings verified by W19 in the browser on 2026-12-16 are cited as **FAB-#** with URLs (§10).

**Coordinates:** board coordinates in mm, origin **top-left** of the 914 × 610 face, X right, Y **down** (reconciled in `docs/LAYOUT.md` 2026-12-16; gravity/"floor-ward" = increasing Y). Where `cad/gears/GEARMAP.md` uses Y-up, convert via `y_layout = 610 - y_gearmap`. This manual also gives every gravity run as a distance **"floor-ward" (FW)** — toward the floor with the piece hanging — so there is zero ambiguity during painting.

**Art-direction baseline (W26 / R2):** This manual implements the restraint and material-truth directives from `REVIEW_R2.md` and `docs/ART_DIRECTION.md`: real 24 mm reborn eyes + photo-lab macro irises (buried sockets), ~65% blood reduction replaced by oil/rust/amber serous seepage, mandatory hero-organ mould smoothing, lightfast PV19/PBr7 pigments, solvent-safe X-27 darkening, 3–4 clinical marker notes only, tarnished equipment-tag plaque, and 4 eyes as the recommended default (Trapped eye cut; user confirms in morning). Real metal and rubber parts are listed in `docs/REAL_MATERIALS.md`.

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

1. **Eye realism & cabochon size (RESOLVED — W26/R2).** Procedural irises (`assets/iris/gen_iris.py`) are **deprecated**.
   **Dominant** and **Crossed-Out** use real **24 mm acrylic reborn doll eyes** (`MAT-A18`, A$13.20/pair) adapted into the
   W7 eyeball cup. **REV4** and **Hidden** (plus Trapped only if re-enabled) use **commercial photo-lab macro human iris
   prints** scaled to **Ø10.0 mm** under a **10 mm glass dome cabochon** (`FAB-3`, A$4.76/100) in the W7 Ø11 mm iris well (§6).
2. **Lung wall thickness.** `materials.md` §1.3 says 2.5–3.5 mm front wall; `PNEUMATICS.md` says 1.5–2.0 mm to keep
   pressure < 3.5 kPa. Pressure scales roughly linearly with wall thickness. This manual casts **2.0 mm nominal**
   and gates on a measured 15 mm inflation (§1.6).
3. **Graphite on gears.** `materials.md` §7.2 recommends graphite powder buffing; `mechanical.md` says avoid loose
   graphite (conductive dust, contaminates blood/flesh paint). Resolution here: graphite is **buffed into a sealed
   finish on non-contact faces only**, never loose on teeth, never within 100 mm of the radar or any open electronics
   (§3.1).
4. **Radar window (RECONCILED).** Radar sits behind the board at **(457, 580)** centre-bottom (`LAYOUT.md`). Keep a
   **Ø70 mm keep-out circle** (`x 422–492, y 545–610`) free of metal, graphite, silicone, blood, and markers (§7.4).
   The top-centre flesh patch P-a `(330–450, 60–160)` is clear of the bottom-centre radar.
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
Print organ moulds/masters in PLA or PETG at **0.08–0.12 mm adaptive layers**, 3–4 walls.

> **MANDATORY FOR HERO ORGANS (Heart + Lungs):** **Never cast hero silicone organs in un-smoothed FDM moulds.**
> Ecoflex 00-30 reproduces **0.08 mm FDM stair-stepping and fingerprints with microscopic fidelity**; a wet-glazed
> silicone heart or lung showing faint topographic 3D-printer rings instantly breaks the illusion (`REVIEW_R2.md` P1-3).
> Choose **Path A** (primer-filler + wet-sand + sealer) or **Path B** (sulfur-free clay-over-core) for Heart and Lungs.

**Path A — Primer-filler + wet-sand + sealer (MANDATORY default for printed moulds):**
1. **Sand:** wet-sand all cavity surfaces 400 → 600 grit (MAT-A12) to knock down primary stair-stepping.
2. **Fill & prime (MANDATORY on hero organs):** fill steps/seams with Timbermate (MAT-A13, dry 30–60 min, re-sand 400),
   then apply **2–3 light coats of Polycraft Primer Filler (MAT-A11)**, 15–20 min flash between coats (follow can),
   cure **24 h**, and wet-sand 400 → 600 until zero layer lines remain under raking light.
3. **Seal (MANDATORY):** 2–3 thin mist coats of Rust-Oleum Clear Ultra Matt (MAT-A10) or clear acrylic, **dry 24 h**
   (`materials.md` §1.4), then pass **Gate G1** (cure inhibition test) before pouring Ecoflex.

**Path B — Clay-over-core alternative (higher organic realism):**
- Print a rough undersized PLA core (2–3 mm smaller than final surface), then hand-sculpt the final 2–3 mm of organic
  texture (adipose lobules, coronary grooves, visceral pleura) in **sulfur-free** Monster Clay or sulfur-free oil clay
  before pulling a silicone/plaster mould. *(Never use sulfur-containing clay — it permanently inhibits platinum Ecoflex cure.)*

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

**Flesh sheets (patches, collars, packing) — Sponge-stipple + fascia strand method:**
*(Replaces the old crumpled-foil method, which left sharp geometric paper-crease facets that read as silicone poured on foil.)*
1. Cast **ADIPOSE-A/B** **3–6 mm** thick onto a **smooth, flat** sheet of baking paper or glossy tile on a level tray;
   vary thickness organically by tilting slightly and feathering the edges thin.
2. Cure overnight, then **tear** (never scissor-cut) margins for irregular organic edges.
3. **Sponge-stipple texture:** mix thinned acetoxy caulk (Selleys Clear Glass MAT-A3 + turps 1 : 1, lightly tinted
   ADIPOSE-A) and **stipple over the flat cast surface with a torn natural sea sponge** (or coarse ripped open-cell foam)
   to build irregular fatty lobules and porous membrane texture.
4. **Fascia strands:** while the stippled caulk is tacky (5–15 min), touch a **soapy toothpick** or gloved fingertip
   into the caulk at the torn perimeter and **pull fine glistening fascia strands** outward so the edges dissolve
   organically onto the surrounding metal/board once mounted (§4, §7.2).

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
Recipe (`materials.md` §1.5 + W22/R2 lightfastness upgrade): **Selleys Clear Glass Silicone** (MAT-A3, 100 % acetoxy) +
**artist-grade oil paint** — specifically **Permanent Alizarin Crimson (PV19, FAB-4)** and **Burnt Umber (PBr7, FAB-5)**
for all blood/vascular/shadow glazes (student dye-lake crimsons fade to candy pink under indoor light), supplemented by
MAT-A5 for white/ochre/blue-violet accents + **Diggers Low Odour Turpentine** (MAT-A4).

| Ingredient | Base glaze (per batch) |
|---|---|
| Acetoxy caulk | 10 mL (≈ a 30 mm bead pushed into a cup) |
| Turpentine | 10–20 mL (1 : 1 to 2 : 1 solvent : caulk by volume; **start 1 : 1**) |
| Oil paint | pea-size total (~0.5 mL), per colour table below |

1. Stir caulk + turps to thin-cream consistency; add oil paint; stir 1 min. Usable **~10–20 min** (UNVERIFIED —
   it skins as acetic acid evaporates); mix small.
2. **Stipple** with torn natural sea sponge or stiff brush in **translucent layers**; build 3–6 layers, **30–60 min between**.
3. Full cure **24 h** before handling/flexing.

| Organ | Layer sequence (PV19 + PBr7 primary; MAT-A5 for ochre/white/blue accents) |
|---|---|
| Adipose flesh | yellow ochre + white wash → PBr7 burnt umber mottling in pits → sparse PV19 capillary flecks (fine liner) → amber serous seepage (§2.2 B4) at metal collars → matte powder (§4.4) |
| Heart | PV19 + PBr7 deep oxblood wash in grooves → PV19 + touch white on raised fibres → yellow ochre fat tracks → blue-violet thin veins → surgical marker lines in black acetoxy paint, fine brush (markers do not bond to silicone) |
| Lungs | muted pink (PV19 + white + touch PBr7) mottle → blue-grey bruising in lobule pits → very sparse black specks → matte powder except recessed creases |
| Throat tissue | ISCHAEMIC base + grey-violet wash → yellow-green at edges (sallow) → *no* wet glaze (dry, starved) |

> **`TEST FIRST` — G4 Paint bond:** paint a cured offcut (e.g. G1 test patch). After 24 h, stretch it 50 % twenty
> times and rub with a dry finger. PASS = no flaking, no tack. Tacky → too much turps; redo at 1 : 1. Flaking →
> release not stripped (§1.5 step 5).

**Do not use on silicone:** acrylics, enamels, alcohol palettes, epoxy, UV resin, acrylic gloss varnish (crack/
delaminate on flexing organs), petroleum jelly / mineral oil / glycerin / KY as "wet" finish (`materials.md` §1.5–1.6).

---

## 2. Blood, Oil, Rust & Serous Seepage System

> **Restraint rule (W26 / `REVIEW_R2.md` P1-2):** Cut blood coverage by **~65%** vs early drafts. Fourteen blood zones
> painted with student acrylics reads as Spirit Halloween ketchup. Real biomechanical horror is far more unsettling
> when blood is **restricted to 4–5 surgical focal zones** (mostly dead oxblood-sepia/black-brown), with **fresh wet
> glossy red limited to 2–3 points only** (`STATIC_01`, `STATIC_02`, and deep inside the stapled X-eye slit), while the
> broader machine is stained with **dark machine oil/grease, dry oxidized rust, and translucent amber-yellow serous
> seepage**.

### 2.1 Physics rules (apply to every drop)
1. **Gravity:** runs go **floor-ward**, straight on vertical faces, deflect around bolt heads/edges, stop and
   **bead/pool at the first horizontal ledge, seam or underside lip**. Paint every run with the board **upright on the
   wall or propped vertical** — never flat on the bench.
2. **Centrifugal spatter:** from a rotating gear, drops leave the **rim tangentially** in the direction of rotation.
   Use **dark machine oil/grease** (`B4-oil`) for gear-train spatter — not blood — except where a gear is directly
   adjacent to a fresh jam site. Drops elongate along the flight path with the **tail pointing back toward the source**.
3. **Age:** old = black-brown, matte, cracked, thin-edged stains; mid = deep oxblood-sepia; fresh = translucent dark
   crimson, glossy. Proportion across the 4–5 focal blood zones: **~85 % matte dried/old, ~15 % surgical wet gloss**.
4. **Contact surfaces clean** (`GEARMAP.md` §6.2): meshing tooth flanks, shaft bores, bearing seats, worm thread,
   chain and sprocket teeth, eyeball surfaces, lid travel paths, ribcage sliding joints, clamp/servo horns.
5. **Wiped/handled** zones are cleaner smears: service screws, the throat valve wheel rim, the equipment tag edge.

### 2.2 Recipes (lightfast PV19 + PBr7; solvent-safe X-27; do not use syrup/food blood — mould + insects in Brisbane)
**B1 — Matte dried blood (rigid surfaces: PLA, MDF, steel)**
Use artist-grade **Permanent Alizarin Crimson (PV19, FAB-4)** + **Burnt Umber (PBr7, FAB-5)** thinned with turps (oil
wash on matte-sealed rigid parts, 48 h dry) **or** Kmart acrylics (MAT-A6) heavily darkened with PBr7/umber + black so
it reads deep oxblood-sepia (never bright student crimson, which fades to candy pink under indoor light).

| Variant | Crimson (PV19) : Burnt Umber (PBr7) : Black | Thinner | Use |
|---|---|---|---|
| B1-base | **3 : 3 : 1** | — | mid-age oxblood stains |
| B1-run | 3 : 3 : 1 | + 1 part thinner/water | gravity runs |
| B1-old | **1 : 4 : 2** | none | black-brown crust/pools |
| B1-pool | 2 : 3 : 2 undiluted, thick | none | pools in seams |

Touch-dry **15–30 min** (acrylic) or **24–48 h** (oil). **Cracked old blood (PLAUSIBLE — TEST FIRST):** brush PVA glue
(FAB-U5), wait until tacky (~10–20 min), paint acrylic B1-old over it in one stroke, dry warm with hairdryer.

**B2 — Wet-gloss fresh blood (rigid, static focal sites ONLY: `STATIC_01`, `STATIC_02`)** — Tamiya X-27 Clear Red (MAT-A7)
1. Lay matte B1-base / B1-old underneath first (X-27 is translucent; on its own it looks like candy).
2. **CHEMISTRY RULE (CRITICAL):** Tamiya X-27 is an **alcohol-solvent acrylic**. **NEVER add water-based acrylic
   (e.g., Kmart craft paint) into X-27** — it curdles and gums immediately.
3. To darken X-27 toward believable venous red, add **1–2 drops of Tamiya X-19 Smoke (FAB-6)**, **Tamiya X-1 Black
   (FAB-7)**, or **black/brown alcohol ink** per ~2 mL X-27 (solvent-compatible; test on G5).
4. Build **2–3 coats, 30 min apart**, dome it on the last coat. Cure **24 h**.
5. Optional thick clots: Reeves Gloss Gel Medium (MAT-B:Reeves) + acrylic B1-old 3 : 1, dabbed (static only).

**B3 — Flexible silicone blood (on silicone organs/flesh)** — acetoxy caulk + **PV19 + PBr7** oil paint
| | Fresh (B3-F — surgical focal points only) | Old (B3-O) |
|---|---|---|
| Selleys Clear Glass Silicone (MAT-A3) | 10 mL | 10 mL |
| Turpentine (MAT-A4) | 10 mL (1 : 1, thicker/glossier) | 15 mL (1.5 : 1) |
| **Permanent Alizarin Crimson (PV19, FAB-4)** | pea (~0.5 mL) | ½ pea |
| **Burnt Umber (PBr7, FAB-5)** | ½ pea | ¾ pea |
| Black oil (MAT-A5) | 1 toothpick tip | 2–3 tips |
| Finish | leave glossy (recessed/focal only) | after 24 h dust thoroughly with matte powder/cornflour (§4.4) |

**B4 — Non-blood industrial & biological fluids (primary weathering across the rest of the board):**
- **B4-oil (Machine grease/oil):** Burnt umber (PBr7) + black 2 : 1 thinned 1 : 3 with turps (or acrylic + gloss gel
  5 : 1 for greasy sheen). Apply around bearings, escapement, gear train spatter arcs, chain run, and valve stem.
- **B4-rust (Dry rust scale):** Real chemical rust (§3.2) on steel parts; Dirty Down Rust Effect (MAT-B) or matte
  burnt sienna + umber stipple at rivets, plate seams, and pipe clamps.
- **B4-serous (Translucent amber-yellow serous seepage):** Selleys Clear Glass Silicone (MAT-A3) 10 mL + turps 10 mL +
  **½ toothpick tip yellow ochre + ¼ tip PBr7 burnt umber**. Dab sparingly at flesh-to-metal collars, lung flange
  margins, and cam-tapper contact bruise. Reads as unsettling biological exudate without Halloween gore.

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

### 2.4 Focal blood map — 5 surgical zones (~65% reduction vs v1)
| ID | Site | Source → run → pool | Age | Recipe |
|---|---|---|---|---|
| BL-1 | **STATIC_01 jammed gear (255, 215)** beside heart | **surgical wet-gloss focal #1:** dark clots packed at flesh/stripped-tooth junctions; 1–2 short runs 30–40 mm FW to nearest ledge | **fresh** recessed core, old dried runs | B2 (X-27 + X-19) + B3-F, B1-old |
| BL-2 | **STATIC_02 jammed gear (720, 215)** | **surgical wet-gloss focal #2:** fresh at stripped teeth + packed adipose; 1–2 short runs 30–50 mm FW; no spatter | **fresh** recessed core, old runs | B2 (X-27 + X-19) + B3-F, B1-old |
| BL-3 | **Crossed-out eye (110, 470)** X-stapled silicone shroud | **surgical wet-gloss focal #3:** old black-brown crust at each staple puncture; **selective wet B3-F strictly deep inside the stapled X-slit**; 1–2 faint thin dried runs 25–45 mm FW | **old** crust + deep slit wet | B3-O, B1-old crackle, B3-F (slit only) |
| BL-4 | **Selective throat & torn trachea (855, 140) / (760, 230)** | old matte dark dried blood strictly at both torn trachea ends (short 15–25 mm crust) + one faint old seam stain at the throat plate; **throat valve (770, 300) stays clean / oil-wiped** (administrative act, no gore) | **old** matte only | B1-old, B3-O |
| BL-5 | **Heart base vessel splices (190, 240)** | subtle old dried `B3-O` rings where organic base vessels clamp into rigid hardware; heart body itself is tissue-coloured + amber serous sheen in grooves, **not drenched in blood** | **old** subtle | B3-O + B4-serous |

**Replaced with Machine Oil, Rust & Serous Seepage (formerly BL-6..BL-14 — NO BLOOD HERE):**
| Former zone | Replacement finish |
|---|---|
| Escapement `(280, 310)` & `(330, 230)`, M1 drive cluster, gear trains | **B4-oil** dark machine grease spatter + clean worn tooth flanks |
| Cam-tapper `(596.7, 182.1)` on flesh patch P-b | **B4-serous** amber exudate + subtle blue-umber bruise (no bright red) |
| Pipe highway flange collars (`y≈365/391`) & throat valve `(770, 300)` | **B4-rust** scale at bolts + **B4-oil** grime; wiped clean rim on valve wheel |
| Flesh patch margins (`P-a`, `P-b`, `P-c`) & flesh-to-metal collars | **B4-serous** translucent amber seepage + matte powdered adipose |
| Chain run `(665, 58)→(801, 68)` & frame inner bottom rail | **B4-oil** dark grease & dust patina only — **zero blood pools on the frame** |

**Zero-blood zones:** dominant eye and lids `(370, 140)`; hidden eye aperture `(440, 330)`; radar keep-out `(457, 580)` (§7.4); equipment tag lettering (`STOP TALKING`) — oil/grime only; all moving tooth flanks; frame rails.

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

**Staple fitting — Crossed-Out Eye X-stapled silicone shroud (replaces rigid PLA bezel stapling):**
*(Never glue decorative staples onto a rigid plastic ring around an exposed eyeball — it pulls the punch.)*
1. Sculpt/cast a **fleshy silicone eyelid/membrane shroud** (ADIPOSE-A/MEMBRANE, 2.5–3.5 mm thick, sponge-stippled per
   §1.6) sized to dome completely over the buried W7 eye housing at `(110, 470)` with ≥ 2 mm clearance over the
   24 mm reborn eyeball's full pan/tilt sweep.
2. Cut a deliberate **X-incision** across the centre of the silicone shroud with sharp small scissors, leaving an
   irregular 6–9 mm central aperture so the moving eyeball is glimpsed *behind* the slit.
3. Bend 6–8 sealed rusted steel staples (§3.2) with pliers into U-bridges spanning each arm of the X-incision (legs
   4–5 mm). Pierce the silicone flaps ~4 mm back from the cut edges and fold/clinch the staple legs flat on the **rear**
   of the shroud, then coat the rear clinched ends with a smooth blob of acetoxy caulk so metal never scratches the
   reborn eyeball.
4. Suture the flaps **partially shut** (not sealed solid) so the 24 mm reborn eye shifts behind the stapled gap,
   staring slightly off-target through the slit. Finish punctures with `BL-3` (old crust at holes, wet `B3-F` strictly
   deep inside the cut).

*Real metal note:* For the bent 4–6 mm mild-steel ribcage rods, sheet-metal cover plates, real steel chain, and
blackened socket-head fasteners, see **`docs/REAL_MATERIALS.md`**. Uncoated mild steel rod (e.g., Bunnings 6.3 mm
round bar) can skip step 2 (vinegar zinc strip) and go straight into degrease → heat-blue / H₂O₂ rust bath → matte
clear seal.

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

### 4.4 Anti-dust strategy & selective wet-gloss sealing
Unprotected acetoxy-glazed silicone grabs airborne lint and becomes a **grey fuzzy dust magnet** within 3 weeks in a
Brisbane room (`REVIEW_R2.md` P1-3).

1. **Matte-powder everything by default:** once external silicone paint (§1.8) cures 24 h, thoroughly dust **all
   exposed organ and flesh surfaces** with **matte silicone matting powder** (or fine cornflour, FAB-U4) using a soft
   dry makeup brush, then blow off excess. This kills residual surface tack and eliminates lint pickup.
2. **Restrict wet gloss strictly to recessed accents:** brush clear acetoxy glaze (MAT-A3 + turps **1 : 1**, no
   pigment) **only** inside deep crevices, coronary grooves, the lower eyelid tear-line, and the 2–3 surgical jam/slit
   focal points where lint will not coat the broad organ face. Cure 24 h.
3. **Maintenance:** dust lightly with a soft dry camera blower/brush every few months; never wipe silicone with
   microfibre or alcohol.

---

## 5. Frame & perimeter finishing (continuous matte-black shadow box)

**Primary direction (W26 / `REVIEW_R2.md` P1-1):** **Drop the fake wood-grain paper foil** — gel-staining printed
paper foil on a thin 15 mm poster frame bolted to 20 segmented 3D-printed PLA extension blocks reads as a dorm poster
frame glued to a plastic tub from off-axis. Instead:
1. Use the **matte-black** Kmart 61 × 91.5 cm frame (or a salvaged real-timber thrift-store frame painted/stained dark).
2. **Hide all 20 printed extension seams:** wrap the 75 mm side perimeter in a **continuous strip of matte-black
   powder-coated aluminium angle / flat bar** (Bunnings `Metal Mate`, see `docs/REAL_MATERIALS.md`, zero woodwork —
   hacksaw mitre or butt-joint corners) **or** a single continuous wrap of **matte-black bookcloth / architectural
   vinyl** bonded smoothly over the assembled PLA extension.
3. Age the inner rebate lightly with dilute grime wash (§3.4) — **no blood pools on the frame rails**.

### 5.1 Legacy fallback — Gel stain on wood-look foil (only if keeping the wood-look Kmart frame)
The "wood" is printed paper/foil over MDF — stain cannot penetrate (`AGENTS.md`, `materials.md` §5).

> **`TEST FIRST` — G7 Frame stain (do this first if using foil frame: needs 48–72 h per coat):**
> On the **rear edge** of the frame (or a hidden 50 mm length): full scuff → gel stain → wipe → cure → matte clear →
> marker test (§8.4). Score after 72 h with a fingernail and a strip of masking tape pressed and ripped off.
> PASS = no lifting. FAIL → switch to the matte-black frame (primary direction above) or acrylic fallback (§5.2).

1. Remove backing/perspex (perspex discarded). Clean with warm soapy water, dry 1 h.
2. Degrease with methylated spirits or IPA on a lint-free cloth (FAB-U3, UNVERIFIED listing).
3. **Micro-scuff** with 600 grit (MAT-A12) or grey Scotch-Brite — light strokes **along the grain print**; stop when
   gloss is dull. **Do not sand through the foil** (thin; MDF fuzz shows instantly). Go even lighter on edges/corners.
4. Tack off dust with a slightly damp cloth, dry 30 min.
5. Stir stain (Bondall Monocel Antique Walnut, MAT-A14); apply an **ultra-thin** coat with a rag along each rail.
6. **Wipe back** after **3–5 min** (UNVERIFIED) with a clean rag along the grain — leave more in corners/mitres.
7. Cure **48–72 h** in Brisbane humidity (`materials.md`). Must not be tacky.
8. Second coat only if darker needed, same method, another 48–72 h.
9. Seal: **2 light mists** Rust-Oleum Clear Ultra Matt (MAT-A10), 15 min apart, dry 24 h.

### 5.2 Lean fallback (acrylic glaze)
Kmart burnt umber + black **3 : 1 + 2 parts water**, brushed thin and wiped along the grain while wet; 2–3 layers,
1 h between; seal as above (`materials.md` §5).

### 5.3 Aging edges
1. Lightly darken inner mitres with grime wash (§3.4); **zero blood on the frame**.
2. Do **not** distress MDF by sanding/denting (exposes raw fuzz). "Handled" wear: rub a fingertip of graphite on outer
   edges, then re-mist matte clear.

---

## 6. Eyes — Hybrid Realism & Buried Sockets

> **Eye count (recommended default — user confirms in morning):** **4 eyes** — **Dominant**, **REV4**,
> **Crossed-Out**, and **Hidden**. The **Trapped** eye `(505, 250)` is **cut by default** (matches original 3–4 eye
> brief, eliminates bellows/gear clashes, reduces visual clutter, saves ~A$30 + 1–2 servos). Firmware keeps Trapped
> eye code intact and disables it in config (`docs/FIRMWARE.md`). If the user re-enables Trapped in the morning, use
> the §6.2 photo-lab macro iris procedure with a dark brown/amber human iris photo.
>
> **`assets/iris/gen_iris.py` is SCRAPPED.** Procedural crypts generated floating geometric artifacts and pie-chart
> masks (`REVIEW_R2.md` P0-1). Never use home-inkjet procedural irises on this piece.

### 6.1 Hero eyes (Dominant + Crossed-Out) — Real 24 mm Acrylic Reborn Doll Eyes
Buy **1 pair of 24 mm round acrylic reborn doll eyes (`MAT-A18`, A$13.20/pair, Aussie Reborn Supplies)** — real
multi-layer optical corneal depth, fibrous iris detail, and natural sclera. This single A$13 spend is the highest-ROI
realism upgrade in the build.

1. **Adapt the W7 gimbal cup:** the W7 eyeball is Ø24 mm (`cad/eyes/scad/eye_params.scad`). Print the W7 eyeball
   rear hemisphere/cup truncated to seat the flat/hollow back of the 24 mm reborn eye so the front corneal apex sits at
   the exact gimbal centre radius (12 mm from pivot). Bond with a bead of clear acetoxy caulk or 2-part epoxy on the
   rear mounting flange only (**never** get solvent/cyanoacrylate near the acrylic corneal front — CA fumes fog acrylic).
2. **Subtle sclera aging (optional):** reborn eyes already have natural off-white sclera. For **Crossed-Out**, add 3–5
   whisper-thin crimson/umber veins (`PV19 + PBr7` on a 000 liner) at the outer margin only, staying well off the
   corneal dome. Leave **Dominant** clean and startlingly human.

### 6.2 Secondary eyes (REV4, Hidden — and Trapped if re-enabled) — Commercial Photo-Lab Macro Iris Prints
1. **Source real human iris photographs:** download **CC0 / public-domain macro photographs of real human irises**
   (e.g., Wikimedia Commons / Unsplash / Pexels macro eye photography — varied natural colours, **not** identical teal):
   - **REV4 `(795, 330)`:** washed-out blue-grey human iris (will be further clouded with cataract wash).
   - **Hidden `(440, 330)`:** pale, watery grey-blue human iris (eerie, light-starved).
   - *(Optional, if Trapped re-enabled):* dark brown / amber human iris.
2. **Prepare print sheet (exact prep):**
   - Create a **6 × 4" (152.4 × 101.6 mm)** canvas at **600 DPI** (`3600 × 2400 px`, sRGB) in GIMP/Photoshop/Python.
   - Crop each macro iris tightly to the limbal ring (keep the dark outer limbal border) and place **3 size brackets
     per eye**: **Ø9.8 mm**, **Ø10.0 mm**, and **Ø10.2 mm** (4 copies of each for spares — easily fits on one 6×4" sheet).
   - Draw a crisp **50.0 mm calibration ruler bar** along the bottom edge so you can verify zero auto-scaling.
3. **Print at a commercial photo lab:** upload/bring the 6×4" JPG to an **Officeworks photo kiosk (FAB-8, A$0.15/sheet)**
   or Kmart photo kiosk. Select **Gloss or Lustre**, **"Do not crop / Fit with border"** (so the kiosk does not zoom
   the sheet). Commercial silver-halide/dye-sub photo prints are dramatically sharper and far more lightfast than home
   inkjet.
4. **Verify & dome under 10 mm glass cabochon (`FAB-3`):**
   - Measure the 50.0 mm calibration bar with calipers; pick the bracket circle that measures **10.0 mm**.
   - Punch cleanly with a 10 mm leather/craft punch or sharp curved nail scissors.
   - Bond the photo **face-up to the flat back of a 10 mm clear glass dome cabochon (`FAB-3`)** with a thin,
     bubble-free coat of clear-drying PVA / Mod Podge (FAB-U5), pressing bubbles outward from centre. Dry **2 h**.
   - Paint the paper backing opaque black (prevents sclera bleed-through).
5. **Eyeball sclera & seating:**
   - Sand W7 Ø24 mm printed eyeball 400 → 800 grit; paint **ivory off-white** (white + yellow ochre + burnt umber ≈
     20 : 1 : ½, never pure white), 2 thin coats. Add subtle corner pink wash and 4–6 fine bloodshot veins (000 liner).
   - Seat the domed cabochon into the W7 Ø11 mm × 1.8 mm iris well on a thin ring of acetoxy caulk; fill the 0.5 mm
     perimeter gap with dark umber/black acrylic as a deep limbal ring.

> **`TEST FIRST` — G8:** assemble one complete eye and view at 1.5 m under room light. PASS = reads as a wet human
> eye with corneal depth, not a flat sticker. Verify dome clearance against lid skin and REV4 shutter wheel sweep.

### 6.3 "Bury every square faceplate" — Socket-dressing procedures (MANDATORY)
**No 60 × 60 mm 4-bolt square PLA bezel (`cad/eyes/`) may ever be visible from the front.** Square project-box lids
with four corner screws scream "Arduino classroom kit" (`REVIEW_R2.md` P0-1). Dress every eye socket so the eye
emerges from a wound, housing, or shadow cavity:

1. **Dominant eye `(370, 140)` — Torn silicone flesh collar:**
   - Mount the W7 bezel recessed 4–6 mm behind the front machinery plane.
   - Cast/drape an **irregular torn ADIPOSE-A/MEMBRANE flesh collar** (sponge-stippled + pulled fascia strands, §1.6)
     completely over all four corners and screw heads of the 60 × 60 mm bezel, leaving only the curved opening for the
     silicone-skinned eyelids (§1.7) to open and blink cleanly (verify ≥ 1.0 mm clearance across full lid travel, Gate G3).
   - Dab **B4-serous** amber seepage in the fold where flesh meets the dark machinery plate; **zero blood** on Dominant.
2. **REV4 eye `(795, 330)` — Recessed oxidised sheet-metal aperture + industrial shutter wheel:**
   - Hide the square PLA bezel behind a **real oxidised steel/aluminium aperture plate** (`docs/REAL_MATERIALS.md`)
     with a rough, bevelled circular inspection cutout (~Ø28–30 mm) and **blackened M3/M4 socket-head cap screws**.
   - Mount the redesigned **asymmetric spoked/slotted industrial shutter wheel** (replacing the 5-paddle plastic ninja
     star in `rev4_occluding_gear.scad`, finished dark weathered steel) rotating intermittently across the aperture.
3. **Crossed-Out eye `(110, 470)` — X-stapled silicone shroud:**
   - Completely bury the 60 × 60 mm bezel under the sculpted **X-stapled silicone membrane shroud** (§3.2) whose torn
     outer edges dissolve via pulled fascia strands into adjacent flesh patch `P-c` and dark metal.
4. **Hidden eye `(440, 330)` — Deep black shadow cavity:**
   - Recess behind an overlapping dark steel cover plate (`CP-2`, `docs/LAYOUT.md`) with a ragged shadow inlet; paint
     cavity walls ultra-matte black (`MAT-A9`) so the eye vanishes completely into darkness when retracted and only
     glints wetly when peeking out into an empty room.

### 6.4 Per-eye treatment summary
| Eye | Position | Hardware / Iris | Socket Dressing & Finish |
|---|---|---|---|
| **Dominant** | `(370, 140)` | **24 mm reborn acrylic eye (`MAT-A18`)** | Buried under torn silicone flesh collar; silicone-skinned eyelids (§1.7); clear acetoxy tear-line at lower lid; **zero blood, zero marker note** |
| **REV4** | `(795, 330)` | **Photo-lab macro human iris** (washed-out blue-grey) + 10 mm glass dome (`FAB-3`) | Buried behind oxidised sheet-metal aperture + asymmetric industrial shutter wheel; **cataract clouding:** 1 mist matte clear on dome + stippled white/yellow wash wiped off pupil centre (test on spare); `REV 4` clinical mark nearby |
| **Crossed-Out** | `(110, 470)` | **24 mm reborn acrylic eye (`MAT-A18`)** | Buried under **X-stapled fleshy silicone shroud** (§3.2) with 6–8 real rusted steel staples spanning the X-cut; tracks slightly off-target behind the slit; `BL-3` old crust + deep slit wet `B3-F` |
| **Hidden** | `(440, 330)` | **Photo-lab macro human iris** (pale watery grey-blue) + 10 mm glass dome (`FAB-3`) | Deep matte-black shadow cavity behind cover plate `CP-2`; cleanest, wettest eye; snaps back on entry |
| *(Trapped — CUT by default)* | *(505, 250)* | *(Disabled in config; user confirms in morning. If re-enabled: photo-lab dark brown/amber macro iris + 10 mm dome, buried in gear/plate cutout.)* | *(—)* |

### 6.5 Eye lubrication
Silicone/PTFE grease only at gimbal pivots, wiped off visible surfaces (`EYES.md`). Nothing on lid skin or reborn acrylic domes.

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
| **Radar window** — sensor behind board at **(457, 580)** | **Ø70 mm keep-out circle** (`x 422–492, y 545–610`) on every layer in front of it: no silicone, no metal/graphite/metallic paint, no blood, no flesh, no marker. Only the plain board/front cover material proven by test. The exact cover material compatibility is UNVERIFIED (`electronics.md`). |
| Gear tooth flanks, bores, bearing seats | bare + lubricated only |
| Worm thread, chain links, sprockets | bare + lubricated |
| Eyeball surfaces & lid travel envelope | no blood/gloss/caulk beyond §6 |
| Ribcage sliding/rotating joints, servo horns, clamp jaws | grime only, no flesh/blood |
| Lung inflation envelope | nothing rigid within 18 mm in front |
| Fluid barbs, clips, fill/drain ports | clean (service + leak spotting) |
| Rigid acrylic mains | no paint/solvent |
| Equipment tag `STOP TALKING` | tarnished/grimed but legible on close inspection; no blood |

> **`TEST FIRST` — G9 Radar after finishing:** with all front layers and finishes fitted, re-run the radar position
> test (walk 0.5–3 m, left/centre/right). PASS = same tracking as before finishing. FAIL → strip anything in the keep-out.

### 7.5 Final grime pass
1. §3.4 wash, very dilute (1 : 8 water), dabbed into: layer-plate edges, between flange collars, around bearing
   carriers, frame inner lip, rear of dark inlets (440,330), (880,300), (490,120), (200,540).
2. Unify: a single very thin matte clear mist over rigid areas (masking eyes, organs, tubes, radar window, teeth).
3. Step back 3 m: if anything reads as a single colour, add age variation, not more blood.

---

## 8. Maker-notes & equipment tag placement guide

> **Anti-literalism rule (W26 / `REVIEW_R2.md` P0-2):** Kill the 155 mm bright silver trophy plaque and cut the 10
> video-game marker notes down to **4 strictly clinical, indifferent shop marks**. Real technicians do not write
> prison tally marks, cheeky `"v2?"` notes, or edgy horror slogans on equipment they maintain.

### 8.1 Equipment tag ("STOP TALKING") — Discovered, not announced
- **Format:** Small (**60–80 mm × 18–24 mm**), **tarnished, oil-stained stamped brass or stamped aluminium industrial
  equipment tag** (or crookedly riveted metal Dymo/steel label) reading `STOP TALKING` in utilitarian stamped capitals.
- **Placement:** Mounted **near the severed throat `(815–885, 195–220)`** or **tucked into the inner frame rebate**,
  partially dulled with `B4-oil` grime wash and fine steel-wool scuffing — so the viewer *discovers* it on a second
  look rather than being hit over the head with a title plate from 3 metres away.

### 8.2 Marker-note style rules
1. One hand: cold, clinical block capitals, single stroke, **3–6 mm cap height**, slight baseline drift, zero theatrics.
2. **Strictly 4 clinical marks total** — no tally marks, no `"v2?"`, no edgy/narrative "hard lines". Let the torn
   trachea, shut valve, and silent straining throat do the talking.
3. Black marker on bare/rusted/light metal; **white** marker on dark gunmetal/blackened steel.
4. Notes go on metal/plastic only — **never on silicone** (heart surgical lines are paint, §1.8).
5. Write **before** the final matte clear (§7.5 step 2) and lightly grime so they look old. The dominant eye has **no** notes.

### 8.3 Positions (4 clinical marks only)
| ID | Content | Position | Substrate |
|---|---|---|---|
| MN-1 | `V1` | heart rib strut, ribcage zone `(130–260, 170–320)`, on the visible bent steel rod/strut face | darkened steel → white |
| MN-2 | `Ø4.0 x2 →` | `(130, 160)` heart-area backplate, open-V arrow pointing to empty planned rib mount holes | dark plate → white |
| MN-3 | `REV 4` | REV4 eye sheet-metal aperture plate `(770, 355)` | oxidised steel → white |
| MN-4 | `CLOSED` *(or stamped inspection mark)* | beside throat artery valve `(770, 300)` | metal bracket/plate → white or black |

*(Deleted per R2 P0-2: tally marks `|||| |||`, `"v2?"`, `[hard line 1]`, redundant flange-collar `REV2` notes, and
struck-through `REV[n]`.)*
Nothing within the radar keep-out `(457, 580)` (§7.4) or on the dominant eye module.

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
- MAT-A11 Polycraft Primer Filler — A$21.99 — https://www.supercheapauto.com.au/paint-panel/paint-panel-preparation/primer — **MANDATORY** for hero organ FDM moulds (§1.2, unless sculpting clay-over-core)
- MAT-A13 Timbermate 250 g — A$10.29 — https://www.bunnings.com.au/timbermate-250g-white-wood-filler_p1560677 — hero mould seams (§1.2)
- MAT-A12 Rocket 400/600 wet & dry — A$7.29 — https://www.bunnings.com.au/rocket-400-600-wet-dry-sanding-sheets-6-pack_p0528064 — moulds, eyes
- MAT-B Ease Release 200 — A$28.92 — https://roweadvanced.com.au/ease-release-200 — optional (lean: petroleum jelly + turps)
- MAT-B Sil-Poxy 14 g — A$34.65 — https://roweadvanced.com.au/sil-poxy — optional repairs/eyelids

**B. Silicone paint, lightfast PV19/PBr7 pigments, flexible blood, serous seepage, flesh webs**
- MAT-A3 Selleys Clear Glass Silicone 310 g — A$18.40 — https://www.bunnings.com.au/selleys-310g-clear-glass-silicone-sealant_p1234951 — §1.8, B3, B4-serous, §4
- MAT-A4 Diggers Low Odour Turpentine 1 L — A$18.35 — https://www.bunnings.com.au/diggers-1l-low-odour-turpentine_p1670043 — thinner, release, clean-up
- **FAB-4** Winsor & Newton Winton Oil 37 mL — **Permanent Alizarin Crimson (PV19)** — **A$11.85** — https://artworxartsupplies.com.au/product/permanent-alizarin-crimson-winton-37ml-winsor-newton-oil-paint *(alt: A$11.00 Paper Place https://www.paperplace.com.au/products/alizarin-crimson-winsor-and-newton)* — lightfast crimson for §1.8/B1/B3
- **FAB-5** Winsor & Newton Winton Oil 37 mL — **Burnt Umber (PBr7)** — **A$11.75** — https://theartshop.com.au/products/winton-oil-colour-37ml-burnt-umber *(alt: A$15.50 Art Shed Online Brisbane dispatch https://www.artshedonline.com.au/winsor-newton-winton-oil-colour-37ml-burnt-umber/)* — lightfast oxblood/oil/serous shading
- MAT-A5 Royal & Langnickel oil paints 15 pc — A$8.00 — https://www.officeworks.com.au/shop/officeworks/p/royal-langnickel-essentials-oil-paint-set-15-piece-da65604 — white, yellow ochre, blue-violet, black accents only (never use its fugitive crimson for blood)

**C. Rigid focal blood, solvent-safe darkener, washes**
- MAT-A6 Kmart/Anko acrylic set 12 pk — A$8.00 — https://www.kmart.com.au/product/12-pack-acrylic-paint-set-43717972/ — grime washes, sclera, rust fallback
- MAT-A7 Tamiya X-27 Clear Red 10 mL — A$3.99 — https://hobbytechtoys.com.au/products/tamiya-x-27-acrylic-clear-red — B2 surgical focal gloss (1 jar is plenty after 65% blood cut)
- **FAB-6** Tamiya X-19 Smoke Gloss Acrylic 10 mL — **A$3.99** — https://www.frontlinehobbies.com.au/tamiya-acrylic-mini-x-19-smoke-10ml-paint-81519 *(alt: A$2.95 Hobbies Online https://hobbiesonline.com.au/products/tamiya-mini-acrylic-x-19-smoke-10ml)* — solvent-compatible X-27 darkener (§2.2)
- **FAB-7** *(alternative to FAB-6)* Tamiya X-1 Black Gloss Acrylic 10 mL — **A$5.31** — https://hobbiesdirect.com.au/model-building/model-paints-finishing-supplies/paints-primers/x-c525
- MAT-B Reeves Gloss Gel Medium 200 mL — A$19.00 — https://www.officeworks.com.au/shop/officeworks/p/reeves-gloss-gel-medium-200ml-ja0357930 — optional clots

**D. Metal, rust & real-material upgrades**
- See **`docs/REAL_MATERIALS.md`** for costed AU listings of real bent 6.3 mm mild steel ribcage rod, real steel jack chain, rubber O-ring throat belt, stainless jubilee clips, blackened M3/M4 socket-head cap screws, 2–3 sheet-metal cover plates, and matte-black aluminium perimeter trim.
- MAT-A8 Pressol graphite 50 g — A$7.80 — https://www.bunnings.com.au/pressol-50g-graphite-powder_p5810046 — §3.1, §3.5
- MAT-A9 Rust-Oleum Ultra Matt Black 340 g — A$19.78 — https://www.bunnings.com.au/rust-oleum-340g-2x-ultra-cover-ultra-matt-black-spray-paint_p0197886 — gear base, shadow cavities, brackets
- MAT-A10 Rust-Oleum Clear Ultra Matt 340 g — A$20.23 — https://www.bunnings.com.au/rust-oleum-340g-clear-ultra-matt-chalked-protective-top-coat_p8910967 — every seal step (likely need 2 cans for the full board, UNVERIFIED coverage)
- MAT-A15 Paslode galv. staples 12 × 2.0 mm — A$6.10 — https://www.bunnings.com.au/paslode-12-x-2-0mm-100g-galvanised-staple-nail-130-pack_p2360409 — X-stapled silicone eye shroud (§3.2)
- MAT-A16 Woolworths white vinegar 2 L — A$1.80 — https://www.woolworths.com.au/shop/productdetails/94706/woolworths-essentials-white-vinegar
- MAT-A17 Gold Cross H₂O₂ 3 % 100 mL — A$5.49 — https://www.chemistwarehouse.com.au/buy/5439/hydrogen-peroxide-3-100ml
- MAT-B Dirty Down Rust Effect 25 mL — A$12.99 — https://www.rnrhobbies.com.au/products/dirty-down-rust-effect-25ml — printed brackets (lean: acrylic)
- MAT-B Rub 'n Buff Silver Leaf — A$15.48 — https://artworxartsupplies.com.au/product/silver-15ml-rub-n-buff — optional hero gears

**E. Frame**
- Primary: matte-black Kmart frame + matte-black aluminium perimeter angle/flat bar (`docs/REAL_MATERIALS.md`) or continuous black bookcloth/vinyl wrap.
- Legacy fallback only: MAT-A14 Bondall Monocel Gel Stain Antique Walnut 250 mL — A$23.47 — https://www.bunnings.com.au/bondall-250ml-antique-walnut-monocel-wipe-on-gel-stain_p0938643

**F. Eyes (PRIMARY — Hybrid Reborn + Photo-Lab Macro)**
- **MAT-A18 (PRIMARY — Dominant & Crossed-Out)** 24 mm acrylic reborn doll eyes, 1 pair — **A$13.20** — https://aussierebornsupplies.com.au/products/24mm-blue-grey-large-pupil-round-acrylic-eyes-reborn-baby-doll-making-supplies
- **FAB-8 (PRIMARY — REV4 & Hidden macro iris prints)** Officeworks 6 × 4" Photo Print — **A$0.15/sheet** — https://www.officeworks.com.au/print-copy/p/photo-prints-pcpgphtocp
- **FAB-3 (PRIMARY — REV4 & Hidden domes)** Beads on Kelly Street clear glass 10 mm round dome, 100 pcs — **A$4.76** sale (reg A$5.95); search https://beadsonkellystreet.com.au/search?q=cabochon+12mm (UNVERIFIED direct 10 mm link). Sibling 12 mm verified A$5.56: https://beadsonkellystreet.com.au/products/cabochon-glass-clear-12mm-round-dome-100pcs.
- MAT-A19 25 mm cabochons 10 pcs — A$3.16 — https://beadsonkellystreet.com.au/products/cabochon-glass-clear-25mm-round-dome-10pcs — optional only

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
