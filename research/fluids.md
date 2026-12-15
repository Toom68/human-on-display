
# FLUID CIRCULATION + PLUMBING RESEARCH PACK
**Project:** HUMAN ON DISPLAY, closed-loop "blood" circulation
**Worker:** Fluid/plumbing research agent
**Evidence date for all listings:** 2026-12-16 (AEST). All prices are AUD and all dimensions are metric.

---

## 0. Executive summary

| Decision | Recommendation | Confidence |
|---|---|---|
| Primary pump | **Kamoer KPHM100, 12 V brushed DC, 100 ml/min, 3 mm ID × 5 mm OD tube**. Amazon AU, $35.73 | Listing verified. Noise not independently measured. |
| Fallback pump | **Core Electronics CE10149 12 V peristaltic pump**, 19–100 ml/min, 3×5 mm tube, $20.65. Bought from an AU stockist with known shipping. | Listing verified. Brand and noise unknown. |
| Upgrade pump (quietest and most precise "heartbeat") | Kamoer KPHM400 24 V stepper ($70.50) + Adafruit TMC2209 driver ($17.05) | Listings verified. The "near-silent" claim is anecdotal (Reef2Reef, seen via search results). |
| Pump fit | **No verified pump fits flat in a 30 mm cavity.** The KPHM100 body is reported as about 42.5 × 42.5 × 79 mm (UNVERIFIED, from manual data quoted in search results). Fix: have the store cut the backing board in **two pieces, leaving a slot** that the pump pokes through. | Design inference |
| Mains | Clear acrylic **10 mm ID × 12 mm OD**, 500 mm lengths (eBay AU, 2 pcs for $24.61). For the exact 12 mm ID spec, use the acrylic 12 × 16 mm 1000 mm 4-pack ($53.57). | Listings verified |
| Organic vessels | Clear silicone **4 mm ID × 6 mm OD**, 5 m (eBay AU, $26.24) | Listing verified |
| Rigid-to-soft transition | Pope 10 mm clear vinyl sleeve, hot-fitted over 12 mm OD tube with a stainless clamp. Brass barbed reducers take it from 10 mm down to 4 mm. | Parts verified. The hot-fit joint is plausible but untested: try it on offcuts first. |
| Topology | **Pure series loop.** Mains are broken at hidden splices and the flow detours through the organs. **Do not use tees to feed branches in parallel**: the 4 mm branches would starve (see §5.2). | Physics calculation |
| Fluid | **Thermaltake T1000 Transparent Coolant 1 L Red** (PC Case Gear, $23; <6 % propylene glycol, corrosion inhibitors). Optional: add food-grade propylene glycol to reach about 20–25 % PG for extra biostatic margin. | Product verified. The PG-fortification idea is plausible but untested. |
| Biocide | Mayhems biocides are effectively unavailable in AU retail: PC Case Gear lists Mayhems Biocide as discontinued, and its "biocide" search returns 0 results. Rely on the PG-based premix, darkness, and a 6–12-month fluid change. | Verified (PCCG) |
| Staining | **No genuinely non-staining red dye was found.** Every dyed fluid should be treated as able to stain porous surfaces, and dyed fluids stain soft tubing over time (r/watercooling consensus, seen via search results). Contain leaks rather than hope the fluid won't stain. | Partly verified |
| Loop volume | About **205 ml** with 10 mm ID mains; about **260 ml** with 12 mm ID mains (§4.4) | Calculation |
| Cost | Lean circulation set ≈ **$159**. With rigid acrylic mains, mini clamps and the extra sleeve clamps ≈ **$251**. Details in the BOM. | Verified prices |

**Budget warning for the Orchestrator:** a working liquid loop is not cheap. Even the lean set is about 45–80 % of a $200–350 total build. The biggest levers are: vinyl mains instead of rigid acrylic (saves about $49), the generic eBay pump instead of Kamoer (saves about $16), and cable ties instead of mini clamps on low-stress joints (saves about $37).

---

## 1. Peristaltic pumps

### 1.1 How a peristaltic pump suits this artwork
A peristaltic pump squeezes a tube with rollers, so the fluid only touches the tube. Its output is **naturally pulsatile**: each roller pass pushes a discrete slug of fluid. It is also **positive displacement**: it pushes regardless of resistance. That has two consequences:

- It self-primes and pushes air through the loop, which makes filling easy.
- **If anything blocks the line downstream, pressure keeps rising** until a tube blows off a barb or the motor stalls. Never place a real, closeable valve downstream of the pump. The throat's valve wheel must be a prop (§5.6).

### 1.2 Candidate pumps (verified AU listings)

| Pump | Voltage / motor | Flow (seller) | Tube | Price | Source | Notes |
|---|---|---|---|---|---|---|
| **Kamoer KPHM100 (DC)** | 12 V brushed, 0.5 A, 3 rollers | 100 ml/min | 3 × 5 mm | $35.73 | [Amazon AU B0CPPKQZCX](https://www.amazon.com.au/dp/B0CPPKQZCX) | Kamoer is a recognised dosing-pump brand and the head is replaceable. Dimensions of about 42.5 × 42.5 × 79 mm and ~105 g come from manual data quoted in Google results: **UNVERIFIED**. |
| Kamoer NKP (DC) | 12 V | ≥70 ml/min | 3 × 5 mm | $28.69 | [Amazon AU B0CHYKS1FZ](https://www.amazon.com.au/dp/B0CHYKS1FZ) | Cheaper Kamoer. The listing says the pump head is easy to remove. |
| **Core Electronics CE10149** | 12 V DC | ~19–100 ml/min | 3 × 5 mm | $20.65 | [Core Electronics](https://core-electronics.com.au/peristaltic-pump.html) | AU stock. Shipping $7+ standard, $11+ express. Core notes the pump was changed "due to supply issues". Brand unknown. |
| Adafruit ADA1150 | 12 V DC | not captured | silicone | $52.35 | [Core Electronics](https://core-electronics.com.au/peristaltic-liquid-pump-with-silicone-tubing.html) | Expensive for what it is. |
| DFRobot Gravity Digital | 5 V (servo-type) | not captured | – | $43.34 | [Core Electronics](https://core-electronics.com.au/gravity-digital-peristaltic-pump.html) | Wrong voltage for a 12/24 V system. Skip. |
| Kamoer KPHM400 (DC) | 12 V/24 V brushed | 400 ml/min | not captured | $63.39 | [Amazon AU B0CJ2LKGBL](https://www.amazon.com.au/dp/B0CJ2LKGBL) | Larger than needed. |
| **Kamoer KPHM400 stepper** | 24 V stepper | 400 ml/min | not captured | $70.50 | [Amazon AU B0CJ2P5343](https://www.amazon.com.au/dp/B0CJ2P5343) | Best for a precise "lub-dub" (§1.5). Dimensions **UNVERIFIED** and probably larger. |
| Kamoer M1-KPK200 | 12 V, knob speed | 25–150 ml/min | 3.2 × 6.4 mm | $76.62 | [Amazon AU B0DXPDZDVY](https://www.amazon.com.au/dp/B0DXPDZDVY) | The seller states **"Noise < 70 dB"**, which is a ceiling, not a "quiet" claim. |
| FTVOGUE DIY head | 12/24 V | >80 ml/min (3×5) | 1×3 / 2×4 / 3×5 | $39.81 | [Amazon AU B07PLBKWFW](https://www.amazon.com.au/dp/B07PLBKWFW) | Generic. |
| Generic "12V DC Dosing Pump" | 12 V | not captured | – | $19.59 (Buy 1, was $20.84) | [eBay AU 127293817541](https://www.ebay.com.au/itm/127293817541) | Cheapest. Unknown motor quality. |
| GROTHEN G928 | 12/24 V | 0–500 ml/min | 6.4 × 9.6 mm | $106.93 | eBay AU (seen in a listing carousel on [377484390275](https://www.ebay.com.au/itm/377484390275)) | Too large and expensive. Note that grothen.com is a parked domain, so the brand cannot be verified. |
| "Flat Type 2×4mm" pump | 12 V | – | 2 × 4 mm | price **UNVERIFIED** | [eBay AU 267869775292](https://www.ebay.com.au/itm/267869775292) | The **only listing described as "flat"**. Dimensions are **UNVERIFIED**, but worth checking for the 30 mm cavity. |

### 1.3 Cheap vs brand
- **Same principle, different tolerances.** Generic 12 V dosing pumps and Kamoer DC pumps share the basic architecture: a small brushed gearmotor driving a 3-roller head. The differences that matter are gearbox noise, roller concentricity, and tube quality. Kamoer ships BPT/PharMed-type pump tube on several models (seen in Kamoer spare-tube listings, e.g. [eBay 237182559782](https://www.ebay.com.au/itm/237182559782)), and BPT generally outlasts plain silicone in pump heads. Tube life in hours was **not verified**.
- **Seller dB figures are not comparable.** One says "<70 dB" (Kamoer M1-KPK200); another, a US lab pump at VXB, says "≤47 dB". Neither gives distance or test method. **No independent dB measurements were found for any candidate.**
- **Anecdotal evidence (Reef2Reef, seen only via Google result snippets):**
  - A stepper pump described as "dead silent. Like put your ear up to it and you still can't hear it" (thread *Peristaltic Pump for Calcium Reactor, page 2*, Nov 2020).
  - A Neptune DOS described as "the most annoying pump. Way to loud for in a living space" (*How loud is a versa?*, Jan 2023).
  - Search-result summaries of these threads attribute noise to driver/PWM whine, worn motor bearings, uneven rollers, and tube squeak against rollers.
  - Source: [Google search](https://www.google.com/search?q=quiet+peristaltic+pump+stepper+motor+noise+dB+reef2reef). **UNVERIFIED** at thread level.

**Takeaway:** buy one good pump (Kamoer), budget for isolating it acoustically, and measure it yourself before committing. A phone dB app at 1 m in a quiet room is crude but comparative.

### 1.4 Recommendation
- **Primary: Kamoer KPHM100 12 V DC ($35.73).** A brand pump with a replaceable head, a known tube size (3×5 mm, matching the 4 mm barb joiners), and modest flow. It runs well under-volted or PWM'd, which helps noise.
- **Fallback: Core Electronics CE10149 ($20.65).** Domestic stock, fast delivery, easy returns. It uses the same tube size, so the plumbing doesn't change.
- **Upgrade path:** KPHM400 stepper + TMC2209, only if the electronics agent is already running 24 V and Trinamic drivers. Trinamic "stealthChop" drivers are widely reported in 3D-printer use as much quieter than A4988/DRV8825. That is general maker-community knowledge, not verified for this pump.

### 1.5 Can the pulse be tuned to a heartbeat?
Yes. Be honest in the artist notes that this is **controlled rhythm, not real cardiac physics.**

- **Natural pump rhythm:** pulse frequency = rollers × rpm = 3 × rpm. Running continuously, a small pump produces several pulses per second. That reads as a flutter or tremor, not a heartbeat. (rpm was not published in the listings captured, so **calibrate it**, see below.)
- **DC pump heartbeat (primary):** the microcontroller fires timed PWM bursts.
  - "Lub" ≈ 150–250 ms on, gap ≈ 100–150 ms, "dub" ≈ 100–150 ms on, then rest. At 60 bpm the rest is about 400–600 ms.
  - Fear state: shorten the rest and raise PWM. Takeover state: lock the timing metronome-perfect. Fight-back: add jitter.
  - DC gearmotors stop at random roller positions, so each burst moves a slightly different volume. That irregularity suits the "organism".
  - Add a 50–100 ms PWM soft-start ramp so the gearbox doesn't clack at every beat.
  - Use a PWM frequency of about 20 kHz or more, which is inaudible. Low-kHz PWM is a classic source of motor whine. This is a plausible, widely used technique; confirm with your driver.
- **Stepper heartbeat (upgrade):** move exactly **⅓ revolution = one roller pass** for "lub" and another ⅓ for "dub", then hold. This gives two identical, crisp pulses per beat and is fully repeatable. That is ideal for the takeover's "metronome-regular" contrast.
- **Calibration (do this, don't trust listings):**
  1. Run the pump at 100 % for 60 s into a measuring jug and record ml/min.
  2. Mark the rotor with paint, then count revolutions in 10 s to get rpm.
  3. ml per roller pass = (ml/min ÷ rpm) ÷ 3.
  4. This lets the controller deliver "x ml per beat".

### 1.6 Noise control for the pump (design rules)
1. **Never screw the pump straight to MDF.** The board will act as a soundboard. Mount it on printed **TPU 95A** grommets or a TPU cradle.
2. Enclose it in a printed "wet pod" with a 3–5 mm foam liner. The pod also provides leak containment (§5.7).
3. Clip all tubes in TPU clips so vibrating tubes don't tap the board.
4. Run at the lowest duty that still gives a visible pulse. Gearbox noise rises with speed.
5. Leave a small amount of slack on the tube between pump and first clamp so tube shake isn't transmitted.
6. Test at night-quiet levels before closing up the cavity.

---

## 2. Pipe highway (straight rigid mains)

### 2.1 Rigid tube options (verified)

| Tube | Size | Pack | Price | Per metre | Source |
|---|---|---|---|---|---|
| **Acrylic, clear** | 10 ID × 12 OD × 500 mm, 1 mm wall | 2 pcs | $24.61 (Buy 1) | ≈ $24.61/m | [eBay AU 860157492209](https://www.ebay.com.au/itm/860157492209) |
| Acrylic, clear | 10 ID × 12 OD × 500 mm | 4 pcs | $21.04 | ≈ $10.52/m | eBay AU, seen in a carousel. **Listing URL not captured: UNVERIFIED as a buyable link.** |
| **Acrylic, clear** | **12 ID × 16 OD × 1000 mm** | 4 pcs | $53.57 (2+ $50.89) | ≈ $13.39/m | [eBay AU 396581901524](https://www.ebay.com.au/itm/396581901524) |
| Acrylic, clear | 12 ID × 16 OD × 500 mm | 4 pcs | $30.31 | ≈ $15.16/m | seen on the same eBay page; URL not captured |
| **Polycarbonate, clear** | 10 ID × 12 OD × 350 mm | 1 pc | $14.80 (4+ $12.58) | ≈ $42/m | [eBay AU 860128692076](https://www.ebay.com.au/itm/860128692076) |
| PCTG (watercooling) | 12 ID × 16 OD × 1000 mm | 4 pcs | price not captured | – | [PC Case Gear search](https://www.pccasegear.com/search?query=petg%20tube) (Thermaltake Pacific PCTG) |
| Acrylic (EK-Loop) | 14 mm OD × 0.5 m | 2 pcs | $26 | – | [PC Case Gear](https://www.pccasegear.com/products/60732/ek-loop-14mm-0-5m-acrylic-hard-tube-2-pack) |

Bunnings and other hardware chains did not show clear rigid acrylic or polycarbonate tube in this size range. Their clear tube is flexible vinyl. Engineering-plastics suppliers were not reached.

**Recommendation:**
- **Lean / beginner:** acrylic **10 × 12 mm** (2 × 2-pack = 4 × 500 mm = $49.22). It matches the cheap Bunnings 10 mm vinyl sleeves and fittings.
- **Faithful to the "12 mm ID" spec and the "thick heroic pipe" look:** acrylic **12 × 16 mm, 4 × 1000 mm ($53.57)**. It gives 4 m, enough for both mains plus practice cuts, but sleeves then need Pope 13 mm or 16 mm vinyl (§2.3).
- **Polycarbonate** is tougher and less likely to crack when cut or clamped, but it's about 3× the price per metre here. Use it only if acrylic cracks on you.

### 2.2 Cutting method for a beginner (proven general practice for acrylic tube)
1. Print a **simple mitre/cut jig**: a U-channel with a 12 mm (or 16 mm) bore and a 1 mm saw slot at 90°. That's 15 minutes of printing, saves cracked tubes, and costs $0.
2. Wrap masking tape around the cut line to reduce chipping.
3. Use a **fine-tooth hacksaw blade (32 TPI)**. Use slow, light strokes and let the blade do the work. Rotate the tube a quarter-turn every few strokes.
4. **Deburr:** run a craft knife around the inside edge, then sand the end flat on 240 → 400 grit paper laid on a flat surface. Put a slight chamfer on the outside edge so the vinyl sleeve slides on without cutting.
   - Optional tool: [EK HD Tube Reamer, PC Case Gear](https://www.pccasegear.com/products/41819/ek-hd-tube-reamer), $21.
5. Flush every cut piece with water to remove swarf. Swarf is a clog source.
6. **Do not** clean acrylic with alcohol, acetone or solvent cleaners. Acrylic is known to craze under stress with solvents. Use water and mild soap. (General materials knowledge, not verified for this specific tube.)

### 2.3 Flexible alternative: clear vinyl (Bunnings, verified)

| Item | Price | Source |
|---|---|---|
| Pope 10 mm × 5 m clear vinyl tubing | $24.81 | [Bunnings search](https://www.bunnings.com.au/search/products?q=pope%20clear%20vinyl%20tubing) |
| Pope 13 mm × 5 m | $29.41 | same |
| Pope 16 mm × 5 m | $41.08 | same |
| Pope 8 mm × 5 m | $20.68 | same |
| Pope 6 mm × 5 m | $11.65 | same |
| Pope 3 mm / 5 mm × 5 m | $9.98 / $14.00 | same |
| GD Watermark 10 mm clear vinyl T-piece, 5-pack | $6.40 | [Bunnings search](https://www.bunnings.com.au/search/products?q=clear%20vinyl%20tube) |
| GD Watermark 10 mm straight connector, 5-pack | $5.30 | same |

**Looks and cost comparison**

| Option | Look | Cost |
|---|---|---|
| Rigid acrylic | Laser-straight, glassy, "industrial instrument". This is exactly the "pipe highway" brief. | ~$49–54 |
| Vinyl | Slightly wavy between clamps, softer reflections, yellows over time | $24.81 for 5 m, which also covers sleeves and leads |

**Durability: vinyl's known weakness is plasticiser.** r/watercooling reports, seen via Google snippets and **UNVERIFIED** at thread level ([search](https://www.google.com/search?q=watercooling+PVC+tubing+plasticizer+gunk+reddit)):
- "Soft tubes, made of PVC, began to turn opaque some weeks…" (*Plasticizer in the loop*)
- "if there is a powdery/cloudy film on the tubes then you'll know it was plasticizer" (*White build up in tubing and blocks*, Aug 2022)
- "After just a week, I've noticed a slight blurring to the tubes" (*Does coolant temperature affect plasticizer leaching?*)
- "The tubes softened so much they shot clean out of the fittings and sprayed…" (*Buy your tubing from a reputable source*)

PC loops run warm (30–45 °C). This loop runs at room temperature, which should slow leaching (inference). Even so, **plan to replace vinyl at 12–24 months**.

**Verdict:**
- Rigid acrylic for the visible mains if the budget allows.
- Vinyl as the lean fallback, clamped every ≤120 mm so it stays straight.
- Vinyl short pieces are used anyway as rigid-to-barb **sleeves**.

### 2.4 3D-printed flange/clamp strategy
- **Material: PETG, not PLA.** Behind glass in a Brisbane summer, PLA can soften (around 55–60 °C glass transition) and creeps under constant clamp load. PETG has more headroom. TPU 95A is for liners.
- **Dual-bore saddle clamp:** one printed part grips both mains at a fixed centre spacing (e.g. 26 mm for 12 mm OD tube, 30 mm for 16 mm OD).
  - Bore = tube OD + 0.3–0.4 mm, with a 1 mm **TPU liner** or printed TPU insert. The liner grips, damps vibration and doesn't crack acrylic.
  - Two-piece design (base + cap), held by 2 × M3 screws. The base screws to the board through **TPU washers** for acoustic isolation.
- **Spacing:** every 150–200 mm for acrylic; every 100–120 mm for vinyl.
- **Level:** print all bases at identical standoff height. Mount using a phone level or a straightedge, and string-line both ends first.
- **"Flange" collars hide the splices.** Every rigid-to-vinyl sleeve joint sits *inside* a decorative 30–40 mm flange collar: fake bolt heads, a printed "gasket" ring, marker note "REV2". From the front the main reads as one continuous pipe, even though it is physically broken where the flow detours through an organ (§5).
  - Print collars with a drain slot at the bottom so a weeping joint shows a drip (detectable) rather than pooling invisibly.
- **Do not let printed parts contact the fluid.** FDM parts are not reliably watertight. Printed parts clamp and hide only.

---

## 3. Organic tubing (arteries/veins)

### 3.1 Silicone tubing (verified listings)

| Tubing | Price | Source |
|---|---|---|
| **Silicone 4 mm ID × 6 mm OD × 5 m, clear** | $26.24 (Buy 1; was $30.51; 2+ $24.93). Main-listing delivery not captured. | [eBay AU 375464741328](https://www.ebay.com.au/itm/375464741328) |
| Silicone 3 mm ID, 1 m (pump leads) | $5.80 | [Core Electronics](https://core-electronics.com.au/peristaltic-pump.html), listed under "Recommended Essentials" |
| iMeistek silicone 3 × 5 mm × 4 m | $30.98 | Amazon AU, seen as a bundle suggestion on [B0CHYKS1FZ](https://www.amazon.com.au/dp/B0CHYKS1FZ) |
| iMeistek silicone 4 × 7 mm × 4 m | price not captured: **UNVERIFIED** | [Amazon AU B0CYPHB84S](https://www.amazon.com.au/dp/B0CYPHB84S) |
| QWORK silicone 4 × 6 mm × 3 m | listing said "cannot be shipped to your selected delivery location" | [Amazon AU B0FG2Y7GNQ](https://www.amazon.com.au/dp/B0FG2Y7GNQ) |
| Multi-size silicone, 0.5–11 mm ID | $10.40–$32 + **$54–57 international delivery** | [eBay 121841722645](https://www.ebay.com.au/itm/121841722645). Avoid: postage kills it. |

**Sizes:**
- Arteries: **4 × 6 mm**. It has thin walls, so it shows pulse twitch and saturated red.
- Pump leads: 3 mm.
- Veins: optionally larger-ID vinyl (6 mm, $11.65), which reads darker (§3.2).

### 3.2 Making arteries bright and veins dark with ONE fluid
A single loop can only carry one fluid colour. Options:

1. **Path-length darkening (free, physics):** a translucent dye looks darker and more saturated through a thicker liquid column (Beer–Lambert behaviour). The same red looks bright in 4 mm tube and deep maroon in 10–16 mm mains or 6–8 mm veins. Put thin vessels on the arterial side and fatter vessels on the venous side.
2. **External coating of vein tubing:** brush a thin layer of RTV silicone (or silicone paint) tinted with a little black/blue-violet silicone pigment onto the outside of vein lengths.
   - Only silicone bonds well to silicone. Acrylic paint flakes off flexed silicone.
   - This is standard SFX/prop practice, but untested on this specific tubing.
   - A blotchy, uneven coat also gives the "aged vessel" look.
3. **Let the dye age it:** dyed coolants stain soft tubing over months. r/watercooling consensus via Google summary: "dye staining on clear soft tubing is very common… sometimes in less than a month" ([search](https://www.google.com/search?q=watercooling+dye+stained+tubing+reddit), **UNVERIFIED** at thread level).
   - For this artwork, uneven staining is arguably on-theme.
   - Accept it as patina, but know it is not reversible and not controllable.
4. **Ageing the surface:** dry-brush matte brown/black silicone pigment into the coating near barbs and clamps ("old blood at joints"). Keep the coating thin so pulse twitch stays visible.

**Plausible but untested:** soaking silicone in solvent + oil pigment to dye it through. **Do not do this.** Solvent-swollen silicone weakens and may leak at barbs.

### 3.3 Joining small tubing to rigid mains: fittings

| Fitting | Use | Price | Source |
|---|---|---|---|
| **Pope 4 mm barbed joiner, 10-pack** | 4↔4 mm silicone joins. The 3 × 5 pump tube also stretches onto it. | $3.95 | [Bunnings search](https://www.bunnings.com.au/search/products?q=pope%20joiner) |
| Pope 4 mm barbed off-take joiner, 25-pack | Alternative | $7.91 | same |
| **Norma 4 mm equal T-piece (plastic, barbed)** | Bleed port, decorative stubs | $1.50 (or Best Offer). AU seller, Midvale WA. Postage not captured. | [eBay AU 302966572846](https://www.ebay.com.au/itm/302966572846) |
| Norma 8 × 4 × 8 mm reducing tee | Only if using 8 mm vinyl mains | $2.95 | [eBay AU 306405285869](https://www.ebay.com.au/itm/306405285869) |
| **Straight barbed brass reducing connector** (variant-select listing) | 10 mm → 4 mm transition | $4.27–$5.77 on search results, free delivery. **The 10→4 variant is UNVERIFIED.** | [eBay AU 920242647736](https://www.ebay.com.au/itm/920242647736) |
| Brass 10 mm to 4 mm straight barbed fitting | Exact part | price unclear; page showed **$34.95 international express** postage: **UNVERIFIED** | [eBay AU 156201342339](https://www.ebay.com.au/itm/156201342339) |
| 6 → 4 mm brass reducer, 2 pcs | Vein 6 mm ↔ artery 4 mm | $26.54 (expensive) | [eBay AU 397071169069](https://www.ebay.com.au/itm/397071169069) |
| EK-Pro G1/4 10 mm barb | Watercooling-grade, threaded port. Overkill. | $19 | [PC Case Gear search](https://www.pccasegear.com/search?query=fitting%2010mm%20barb) |

**Clamps (the "jubilee clip" side):**

| Clamp | Use | Price | Source |
|---|---|---|---|
| **Holman 13–20 mm stainless hose clamp** | Vinyl sleeve over 12 mm OD tube | $1.37 each | [Bunnings search](https://www.bunnings.com.au/search/products?q=hose%20clamp) |
| Kinetic 6–16 mm 304 stainless clamp | Smaller sleeves | $1.13 each | same |
| Kinetic 30-piece 6–29 mm assorted set | Covers everything | $14.95 | same |
| **ZTAOOPOU mini clamps 6–8 mm, 304 stainless, 20-pack** | 4 × 6 silicone on barbs. Band 9 mm wide, 0.6 mm thick (seller). | $36.57 | [Amazon AU B0HK8QCRVJ](https://www.amazon.com.au/dp/B0HK8QCRVJ) |
| Mini hose clamps 8–10 mm, 12-pack | Cheaper alternative | $27.89 | [Amazon AU B0FQBR53XG](https://www.amazon.com.au/dp/B0FQBR53XG) |

The ZTAOOPOU listing makes a useful point: choose clamp size by the **hose OD measured when pushed onto the barb**, not by ID.

**Standard joint spec (use everywhere):**
- Silicone on barb: push at least **2 barb ridges past the last ridge** (≈8–10 mm).
- Mini clamp on every joint between the pump outlet and the first organ (highest-pressure section).
- Lean option downstream: two tight nylon cable ties at 90° to each other. This is common aquarium/hobby practice: plausible, lower security.
- Vinyl sleeve over rigid tube:
  - Soften the vinyl end in just-boiled water for about 30 s.
  - Push **15–20 mm** onto the chamfered acrylic.
  - Fit a stainless clamp once it cools.
  - Do the same on the barb side.
  - **The 10 mm vinyl over 12 mm OD fit is UNVERIFIED.** Test on an offcut before buying in bulk. If too tight, use 13 mm vinyl.
- Barbs into vinyl: same depth rule, with a stainless clamp.

---

## 4. The fluid

### 4.1 Candidates compared

| Fluid | Pros | Cons | Verdict |
|---|---|---|---|
| **PC premix: Thermaltake T1000 Red, 1 L** ($23, [PC Case Gear](https://www.pccasegear.com/products/45540/thermaltake-t1000-transparent-coolant-1l-red)) | Transparent red. "Flow like pure water". Composition **PG <6 %, water <94 %**. "Anti-corrosion protection… copper, nickel, brass, aluminium" (product page, verified). Brass barbs are covered. Designed for long-term circulation. | Dyed, so it will stain soft tubing over time and almost certainly stains porous surfaces (MDF, paper, fabric) if it leaks. **Leak-stain behaviour UNVERIFIED.** <6 % PG is below published inhibitory levels (see PG row). Thermaltake's page says "Do not use tap water or distilled water as your coolant", which is a marketing position, not data. | **Recommended base.** |
| **Distilled/demineralised water + biocide + dye** | Cheapest. SCA Demineralised Water 5 L $9.99; Flashlube Distilled 1 L $7.49 ([Supercheap Auto](https://www.supercheapauto.com.au/search?q=distilled%20water)). | Needs a reliable biocide and a reliable non-staining dye. Neither was found verified in AU retail (§4.2). r/watercooling summary (UNVERIFIED): running distilled-only for 6 months is "generally considered risky", and growth starts when contaminants or light get in ([search](https://www.google.com/search?q=watercooling+distilled+water+only+algae+growth+6+months+reddit)). | Use for **flushing and leak testing** only. |
| **Water + food-grade propylene glycol (PG)** (eBay AU 1 L, $26.49 free delivery: [254958950342](https://www.ebay.com.au/itm/254958950342)) | Literature summary via Google (UNVERIFIED secondary): PG inhibits bacterial growth from about **10 % v/v**; bactericidal at **25–50 %** depending on organism. Compatible with silicone and PVC (it's the base of PC coolants). Lowers freezing point (irrelevant). | Raises viscosity slightly, which damps the pulse slightly. Needs its own colour. | **Recommended additive:** fortify T1000 (§4.3). |
| **Glycerin-water** | Raises viscosity, which gives slower, "thicker" blood-like flow. Non-toxic. | At low dilution glycerol is an easily used carbon source for microbes (plausible; **UNVERIFIED** here). Hygroscopic. Sticky leaks. More viscous fluid slightly increases pump load and damps the pulse. ~30 % glycerol ≈ 2.5 mPa·s (general data, unverified here). | **Not recommended.** No advantage over PG. |
| **Mineral oil** | Non-conductive. No algae. | Silicone absorbs oils, causing swelling, softening and loss of tear strength (Viper Performance Hoses, via [search](https://www.google.com/search?q=mineral+oil+silicone+tubing+swelling+compatibility)). Likely extracts PVC plasticiser (inference). Needs oil-soluble dye. Leaks leave **permanent greasy stains** on MDF. | **Reject.** |
| Mayhems Pastel / opaque coolants | Opaque blood look | Particle-based. Commonly reported to settle and gum small passages (**UNVERIFIED**). 4 mm tubes and brass reducer bores are exactly where this would clog. Mayhems site returned HTTP 500. | **Reject** for 4 mm tubing. |

### 4.2 Biocides: what's real in AU right now
- **Mayhems Biocide Extreme** has been rebranded **"Hades H2O Extreme"**. It is a copper-sulfate-based additive: 15 ml, pure-water loops only, dosing "1 drop per litre initially, plus 1 drop every three months".
  - Source: Google summary of Mayhems/ModMyMods/Performance-PCs pages. Mayhems' own site returned **HTTP 500**, so this is **UNVERIFIED** from the manufacturer.
  - Copper sulfate at ppm doses is not expected to attack silicone or PVC (inference). The bigger question is availability.
- **PC Case Gear:**
  - "Mayhems Biocide 10ml" shows *"This product has been discontinued"* (via Google result).
  - A PCCG search for "biocide" returned **0 results** ([verified](https://www.pccasegear.com/search?query=biocide)).
  - A PCCG search for "Mayhems" also returned 0 results.
- r/watercooling thread *"Buying Mayhems Biocide+ and Inhibitor+ in Australia (without paying an atrocious amount of shipping)"* (Jan 2026, seen via Google; **UNVERIFIED** content) suggests local supply has dried up.
- Performance-PCs (US) has an AUD storefront. The product page wasn't reachable; it redirected to the home page. **UNVERIFIED** price and shipping.
- **Household options to avoid:**
  - Bleach: oxidises dyes and degrades tubing over time. Use it only as a one-off cleaner, flushed thoroughly.
  - Aquarium algaecides: designed for dosing open tanks, compatibility unknown.
  - Isopropyl alcohol in the loop: risks crazing acrylic.

**Strategy instead of an unobtainable biocide:**
1. Fortify with PG to about 20–25 %.
2. Keep the loop dark: the rear cavity is dark and red dye blocks some light.
3. Seal the loop (no open vent).
4. Clean fill procedure.
5. Scheduled fluid change.

### 4.3 Recommended fluid recipe (plausible, untested)
- **Fill fluid:** 4 parts Thermaltake T1000 Red + 1 part food-grade PG gives about 25 % PG (≈0.8 × 6 % + 20 %).
- Mix 300 ml (240 ml T1000 + 60 ml PG). Keep the remaining ~760 ml of T1000 sealed for top-ups and the 6–12-month refill.
- **Test before committing:**
  - Leave short offcuts of each tube (silicone, vinyl, acrylic) in a jar of the mix for 2 weeks. Check for clouding, swelling, softening, and colour transfer.
  - Wipe a drop on scrap Kmart-frame MDF and on painted, printed PETG. Note whether it stains, and whether water + dish soap removes it. That **is** your leak-staining test.
- **Food colouring** stains silicone. Google summary of [search](https://www.google.com/search?q=food+colouring+stain+silicone+tubing): "Yes, food coloring can stain silicone tubing". It also feeds microbes (inference). Do not use it.

### 4.4 Loop volume estimate

| Section | Geometry | Volume |
|---|---|---|
| Two mains, **12 mm ID** × 800 mm | 2 × π × 6² × 800 mm³ | **181 ml** |
| *(alt.)* two mains, **10 mm ID** × 800 mm | 2 × π × 5² × 800 mm³ | *126 ml* |
| Organic tubing 4 mm ID × 4 m | π × 2² × 4000 mm³ | **50 ml** |
| Pump leads 4 mm ID × 0.5 m | | 6 ml |
| Pump tube 3 mm ID × ~0.3 m | | 2 ml |
| Sleeves, reducers, tees (allowance) | | ~5 ml |
| Header/bubble trap: 10 mm ID × 200 mm acrylic offcut, about half filled | | 8–16 ml |
| **Total** | | **≈ 260 ml (12 mm mains) / ≈ 205 ml (10 mm mains)** |

**Flow consequences at 100 ml/min (KPHM100 full speed):**

| Location | Velocity at 100 ml/min | Visibility |
|---|---|---|
| 4 mm tube | ≈ 133 mm/s | Lively |
| 10 mm main | ≈ 21 mm/s | Slow |
| 12 mm main | ≈ 15 mm/s | Almost still |

- Turnover ≈ 2–2.6 min at full speed.
- Under heartbeat bursts (average perhaps 20–40 ml/min) turnover is 5–13 min.
- The calm mains vs twitching vessels contrast suits the "highway vs flesh" idea.
- Pressure drop through 4 m of 4 mm tube at 100 ml/min (laminar, Re ≈ 530) is only about **1.1 kPa (0.011 bar)**. The pump is barely loaded, which is good for noise and tube life.

---

## 5. Hydraulic design

### 5.1 Topology: one series loop, with splices that look like branches

```
 FRONT VIEW (schematic, not to scale)            914 mm wide
 ┌──────────────────────────────────────────────────────────────────────────┐
 │  SUPPLY MAIN (clear rigid, bright red)  ═══[F1]═══════════[F2]══════╗    │
 │  RETURN MAIN (clear rigid, dark)        ═══[F4]═══════════[F3]═══╗  ║    │
 │                                            ║                     ║  ║    │
 │     (both mains level, dual-bore          ║                     ║  ║    │
 │      PETG clamps every 150-200 mm)        ║                     ║  ║    │
 │                                            ║   ┌─ LUNG L ─┐     ║  ║    │
 │   THROAT: sealed decorative stub  ×valve  ║   │  4mm art. │◄────╫──╝    │
 │   (NOT connected, darker fluid)           ║   └────┬─────┘     ║ (F2: supply
 │                                            ║        ▼            ║  exits main)
 │           HEART ◄── 4mm ── LUNG R ◄────────╫────────┘            ║       │
 │           (bleed tee ▲ at top)             ║                     ║       │
 │              │ 4-6mm "vein" (dark-coated)  ║                     ║       │
 │              └─────────────────────────────╫──────────────►[F3]══╝       │
 │                                            ║            (F3: re-enters   │
 │  [F1] supply enters from pump through slot ║             return main)    │
 │  [F4] return leaves to pump through slot ══╝                             │
 │                                                                          │
 │  ───────────── printed drip gutter along bottom inside frame ─────────── │
 └──────────────────────────────────────────────────────────────────────────┘

 REAR CAVITY (30 mm) / BOARD SLOT DETAIL
   return main [F4] ─► 4mm ─► HEADER/BUBBLE TRAP (vertical, highest point
                              of the rear path, air cushion on top, capped)
                              │
                              ▼
                   ┌──── WET POD (PETG tray, foam-lined, leak sensor) ────┐
                   │  pump inlet ◄─┘   KPHM100   └─► pump outlet ──► [F1] │
                   └──────── sits in board slot, ~13-15 mm proud ─────────┘
   ELECTRONICS: upper half of cavity, ABOVE and beside the wet pod, never below it.
```

**Flow sequence:**
1. Pump outlet → [F1] supply main (left → right).
2. At [F2] the supply main ends inside a flange collar. A 10 → 4 mm reducer feeds the arterial 4 mm silicone.
3. 4 mm artery → **lung L** zone → **lung R** zone. (The lungs are air-driven; their vessels drape over or into them, not through them.)
4. → **heart**, with a bleed tee at its top.
5. Dark-coated "vein" → [F3] return main (right → left).
6. [F4] → header/bubble trap → pump inlet.

**Optional extra splice:** to add another organ detour, break a main at a further flange collar (e.g. mid-supply) and run a loop out through more organic tubing and back into the next segment. Each break uses two reducers and two sleeves.

### 5.2 Why series and not "real" branches
Laminar flow resistance scales as **L / r⁴**. Compare a 100 mm length of 10 mm ID main bypassed by a 1 m length of 4 mm ID branch:
- r⁴ ratio = (5/2)⁴ ≈ 39.
- Length ratio = 10.
- So the branch has ≈ **390× the resistance** and receives roughly **1/390 of the flow**.

A tee-fed branch would therefore look dead and would collect air and stagnant fluid. Series routing removes **all** flow-balancing work: every vessel carries the full pump flow. If a true parallel branch is ever wanted, it needs a deliberate restriction in the main between the tee points. That adds complexity and noise and is not recommended.

### 5.3 Making the pulse visible
Uniformly filled red tubing doesn't show motion by itself. Visible cues, in order of reliability:

1. **Wall twitch:** thin-wall 4 × 6 silicone near the pump outlet visibly flexes with each roller pass. This is expected behaviour of compliant tube under pulsatile flow; the size of the effect is untested here.
2. **Compliance + restriction (plausible, untested):** place a short, softer, larger-bore "aneurysm" segment (e.g. 6–8 mm silicone, 50 mm long) *upstream* of a narrower section. It will swell on each pulse. Place it on the heart's surface.
3. **A deliberate travelling bubble:** a small air bubble moving along a clear main is the most legible "flow" indicator. However, bubbles migrate to the header and get trapped, and stray bubbles can tick or gurgle. Experiment only. The default design aims for bubble-free.
4. **Keep the air cushion on the return side.** The header's trapped air acts as a pulse damper (compliance), so put it before the pump inlet, never between the pump outlet and the arteries.

### 5.4 Fill and bleed procedure
**Tools:** funnel or 50–60 ml syringe (syringe listing not researched: **UNVERIFIED**), towel, bowl, the T1000/PG mix.

1. **Dry assembly and leak test with distilled water first, not dye:**
   - Place paper towels under every joint and lay the whole loop flat on a table, *outside* the frame.
   - Run it for **24 h**.
   - Any spot on the paper means re-seat that joint.
2. Drain. Flush once more with distilled water, then drain.
3. Mount the loop in the frame. Keep the header cap off; the header is the highest point in the rear path.
4. Pour or syringe fluid into the header. Run the pump at low PWM in short bursts. The peristaltic pump self-primes and pushes air ahead of the fluid toward the header.
5. **Bleed the heart:** open the heart's top bleed tee by removing its plug (an M4 screw pushed into a short 4 mm silicone stub, with a mini clamp over it). Run until fluid with no bubbles appears, then re-plug.
6. **Burp:** gently tilt the frame ±15° side to side, and tap the mains, to free bubbles trapped at high points.
7. Top up the header to about half-full. **Leave an air cushion** (it buffers thermal expansion and damps pulses), then cap it.
8. Run 1 h at fear-state speed, check, and top up again.

### 5.5 Reservoir or not?
**Recommendation:** no traditional reservoir. Use a **small sealed header/bubble trap**, a vertical offcut of the rigid tube capped at the top. It does four jobs:
1. Fill port.
2. Bubble collector (air rises out of slow-moving return fluid).
3. Expansion space (Brisbane temperature swings).
4. Level indicator for evaporation and slow leaks.

Silicone tubing is gas- and vapour-permeable (a general material property; rate unverified for this tubing), so expect a slow level drop. The header makes that visible.

### 5.6 The throat artery (cut off "administratively")
- Make it a **sealed decorative stub** that is not connected to the loop.
  - A length of 4 mm silicone pre-filled with darker fluid (T1000 + a drop of black/blue, or aged fluid).
  - Both ends blocked with plugged barbed joiners.
  - Routed so it appears to leave the supply main at a dummy barb on a flange collar.
- The tiny valve wheel is a **printed prop** on the stub.
- **Why:**
  - A real closed valve on a live positive-displacement loop is a pressure hazard.
  - A real tee would create a stagnant dead leg that collects air and growth.
  - The darker, still fluid reads correctly as under-perfused.
  - Zero additional leak paths in the live loop.
- If a real valve is ever wanted, it must be on a side branch with the loop's flow path still open, never in series.

### 5.7 Leak containment and separation from electronics
1. **Wet pod:** the pump sits in a printed PETG tray with walls ≥10 mm, a foam liner and a drain lip. Seal the tray seams with clear silicone sealant (FDM layer lines weep).
   - Place an **Adafruit Simple Water Detection Sensor ($4.10, [Core](https://core-electronics.com.au/catalogsearch/result/?q=water+leak+sensor))** in the tray.
   - The controller **stops the pump and enters a "real fault" state** on detection. This is distinct from simulated malfunctions, per the project rules.
2. **Gravity rule:** electronics are never below or beside plumbing at the same height. Put the pump and all wet joints in the lower part of the cavity, the controller and power in the upper part, and add a printed drip-shield over any wire that must cross below plumbing.
3. **Front drip gutter:** a printed, painted-black gutter along the bottom inside the frame, hidden in the lowest machinery layer, catches front drips. Optional second leak sensor.
4. **Board slot:** the backing board is cut by the store into **two pieces with a ~45 mm gap**, joined by printed splice plates. That needs no builder woodwork; Bunnings does straight cuts.
   - The pump pod straddles the gap. Pump depth ~42.5 mm (UNVERIFIED) = 30 mm cavity + board thickness + ~5–10 mm proud.
   - The proud section hides behind a gear or cover in the front layers.
   - The gap also routes tubes front ↔ back.
   - **Measure your actual pump before ordering the cut.**
5. **Seal the surfaces:** paint or clear-coat all MDF and printed surfaces near plumbing so leaks wipe off instead of soaking in.
6. **Power:** the pump runs from the same RCM-marked 12/24 V supply. A low-voltage DC pump with no mains near the fluid is the main safety argument for this design.

### 5.8 Fitting and clamp standard (summary)
- One transition style everywhere: **rigid tube → vinyl sleeve (stainless clamp) → brass barbed reducer → silicone (mini clamp)**.
- All wetted parts are acrylic, PVC, silicone, BPT pump tube, nylon/PP (Norma) or brass. Brass is covered by T1000's inhibitors.
- **No printed wetted parts. No unsealed metals other than brass.**
- Every barb gets a clamp or double tie. Every sleeve gets a stainless clamp. Every joint is inspectable (flange collars are removable caps).

---

## 6. Failure modes and maintenance

### 6.1 What leaks first (most to least likely)
1. **Rigid-to-vinyl sleeve joints.** Smooth tube has no barb to grip, so these depend entirely on the clamp and fit, and are disturbed when the frame is moved. Mitigation: clamp properly, keep insertion at 15–20 mm, and don't let mains carry tubing weight.
2. **Barbs on the pump outlet side.** This is the highest pressure in the loop, and pressure spikes if anything kinks. Mitigation: mini clamps, and no kinks or bends tighter than about 5× tube OD.
3. **Joints flexed by mechanism motion:** vessels draped on moving lungs or the ribcage. Mitigation: strain-relief loops and TPU clips, so tubing never pulls on a barb.
4. **Pump tube rupture** after fatigue (§6.2).
5. **Header cap.** Mitigation: screw cap with an O-ring or a clamped silicone plug, checked at every top-up.
6. Cracked acrylic at over-tight clamps (crazing grows into cracks). Mitigation: TPU liners and hand-tight screws only.

### 6.2 What ages
| Component | Ageing mode | Expected interval |
|---|---|---|
| **Pump tube** (BPT/silicone in head) | Fatigue, flat-spotting (especially if parked under a roller for days), wall thinning, flow loss, eventual split | Inspect 3-monthly; replace **6–12 months**. Lifetime hours **UNVERIFIED**. Intermittent heartbeat duty should extend it. |
| Clear vinyl | Plasticiser leaching causes clouding and film, then yellowing and softening (r/watercooling reports, UNVERIFIED) | Replace at 12–24 months or when cloudy |
| Silicone vessels | Dye uptake (staining) and slow evaporation; mechanically durable | Staining is cosmetic; replace if a barb joint tears |
| Fluid | Dye fade, microbial growth, concentration change from evaporation | Change **6–12 months** |
| Acrylic | Crazing from solvents or stress; scratches | Long-lived if never solvent-cleaned |
| Pump motor (brushed DC) | Brush and gear wear, rising noise | 1–3 years (**UNVERIFIED**). Keep a spare pump; it's cheap. |
| TPU liners/grommets | Compression set | Replace when the clamp loosens |

### 6.3 What clogs
- **The narrowest bores:** brass reducer and barb bores (≈2–3 mm) and 4 mm tubes.
- **Sources:**
  - Acrylic swarf from cutting: flush after every cut.
  - Plasticiser film or flakes from vinyl.
  - Biofilm.
  - Dye precipitate if fluids are mixed: never mix coolant brands.
  - Pastel or particle coolants.
  - PG not fully mixed: pre-mix in a bottle.
- **Symptoms:** pump note changes (labouring), pulse weakens downstream, header level fluctuates.

### 6.4 Maintenance schedule
| When | Task |
|---|---|
| Build day | 24 h distilled-water leak test on paper towels. Material-soak test of tubing offcuts and stain test on MDF/PETG scraps. Calibrate ml/min and rpm. Measure pump noise at 1 m. |
| Days 1–7 | Daily: check header level, paper-towel check under the wet pod and front gutter, listen for new pump noises. |
| Monthly | Check header level and top up with **reserved T1000 mix**, not water, so concentration doesn't drift. Look for bubbles, cloudiness, film or floaters. Press the leak sensor with a damp finger to confirm the fault state triggers. |
| 3-monthly | Remove flange collar caps and inspect sleeve joints for weeping, salt/dye crust or loose clamps. Inspect the pump tube for flattening. Wipe dust off the mains (water + mild soap only). |
| 6–12 months | **Drain, flush (distilled ×2), refill** with fresh mix. **Replace the pump tube.** Replace any clouded vinyl. Re-run the 24 h leak test before re-hanging. |
| 12–24 months | Replace vinyl sleeves and leads. Evaluate silicone staining (keep it as patina or replace). Consider a pump replacement if noise has risen. |
| Before transport | Drain or at least lay flat. Cap the header. Never carry the frame by the mains. |

**Long idle periods:** if the artwork is switched off for weeks, have the controller (or the builder, by hand) rotate the pump so no roller rests on the same tube spot. Better still, unlatch the pump head tube. Firmware can also do a tiny "exercise" move daily when powered.

---

## 7. Evidence quality notes
- **Verified on live pages (2026-12-16):**
  - All prices in the BOM table not marked UNVERIFIED.
  - T1000 composition and claims.
  - PCCG biocide search = 0 results.
  - Core shipping tiers.
  - Bunnings tubing, clamp and joiner prices.
- **Secondary only:**
  - Reddit and Reef2Reef content was seen **only as Google result titles, snippets and AI summaries**. Reddit itself was blocked from the research browser (network block; old.reddit required login).
  - Treat those quotes as **UNVERIFIED** indicators of community consensus, not citations.
- **Unavailable:**
  - Mayhems official site (HTTP 500).
  - Kamoer official product page (404).
  - GROTHEN brand site (parked domain).
  - Pump physical dimensions from manufacturers.
  - Any independent noise measurements.
- **Untested (design proposals):**
  - Hot-fit vinyl-over-acrylic sleeve fit.
  - PG fortification ratio.
  - Wall-twitch and aneurysm pulse visibility.
  - Board-slot pump mount.
  - Leak-stain behaviour of the chosen fluid.
  - Each has a cheap bench test described above. Run them before buying in quantity.

---

## BOM COSTED

**Tier key:** **L** = lean core (required). **U** = upgrade/recommended addition. **S** = may already be in the electronics BOM (shared). Shipping is listed where it was visible; otherwise it shows as "not captured".

| # | Item | Spec | Qty | Unit price AUD | Total AUD | Supplier | URL | Evidence date |
|---|---|---|---|---|---|---|---|---|
| 1 | **L** Peristaltic pump (primary) | Kamoer KPHM100, 12 V brushed DC, 0.5 A, 100 ml/min, 3 × 5 mm tube, 3 rollers | 1 | 35.73 | 35.73 | Amazon AU | https://www.amazon.com.au/dp/B0CPPKQZCX | 2026-12-16 |
| 2 | **L** Silicone tubing (arteries/vessels) | 4 mm ID × 6 mm OD, clear, 5 m (delivery not captured) | 1 | 26.24 | 26.24 | eBay AU | https://www.ebay.com.au/itm/375464741328 | 2026-12-16 |
| 3 | **L** Clear vinyl tube (sleeves, leads; lean mains) | Pope 10 mm × 5 m | 1 | 24.81 | 24.81 | Bunnings | https://www.bunnings.com.au/search/products?q=pope%20clear%20vinyl%20tubing | 2026-12-16 |
| 4 | **L** Brass barbed reducer 10 → 4 mm | Straight barbed brass reducing connector. Variant-select listing, free delivery. **10→4 variant UNVERIFIED.** Upper price used. | 4 | 5.77 | 23.08 | eBay AU | https://www.ebay.com.au/itm/920242647736 | 2026-12-16 |
| 5 | **L** 4 mm barbed joiners | Pope 4 mm barbed joiner, 10-pack | 1 | 3.95 | 3.95 | Bunnings | https://www.bunnings.com.au/search/products?q=pope%20joiner | 2026-12-16 |
| 6 | **L** 4 mm equal tee | Norma plastic barbed T-piece (bleed port + decorative stub). Postage not captured. | 2 | 1.50 | 3.00 | eBay AU (ToolMech, WA) | https://www.ebay.com.au/itm/302966572846 | 2026-12-16 |
| 7 | **L** Stainless hose clamps (sleeves) | Holman 13–20 mm stainless | 4 | 1.37 | 5.48 | Bunnings | https://www.bunnings.com.au/search/products?q=hose%20clamp | 2026-12-16 |
| 8 | **L** Coolant | Thermaltake T1000 Transparent Coolant 1 L Red (PG <6 %, inhibitors). Shipping not captured. | 1 | 23.00 | 23.00 | PC Case Gear | https://www.pccasegear.com/products/45540/thermaltake-t1000-transparent-coolant-1l-red | 2026-12-16 |
| 9 | **L** Demineralised water (flush + leak test) | SCA Demineralised Water 5 L | 1 | 9.99 | 9.99 | Supercheap Auto | https://www.supercheapauto.com.au/search?q=distilled%20water | 2026-12-16 |
| 10 | **L/S** Leak sensor (wet pod) | Adafruit Simple Water Detection Sensor, digital out. Shipping $7+ standard. | 1 | 4.10 | 4.10 | Core Electronics | https://core-electronics.com.au/catalogsearch/result/?q=water+leak+sensor | 2026-12-16 |
| | | | | **Lean subtotal** | **159.38** | | | |
| 11 | **U** Rigid acrylic mains | 10 mm ID × 12 mm OD × 500 mm, 1 mm wall, 2-pack | 2 | 24.61 | 49.22 | eBay AU | https://www.ebay.com.au/itm/860157492209 | 2026-12-16 |
| 12 | **U** Mini clamps for silicone-on-barb | ZTAOOPOU 304 stainless, 6–8 mm, 20-pack | 1 | 36.57 | 36.57 | Amazon AU | https://www.amazon.com.au/dp/B0HK8QCRVJ | 2026-12-16 |
| 13 | **U** Extra sleeve clamps (rigid mains need 8 total) | Holman 13–20 mm stainless | 4 | 1.37 | 5.48 | Bunnings | https://www.bunnings.com.au/search/products?q=hose%20clamp | 2026-12-16 |
| 14 | **U** Food-grade propylene glycol | PG USP 100 %, 1 L, free delivery. Listing matched to search-result price by title. | 1 | 26.49 | 26.49 | eBay AU | https://www.ebay.com.au/itm/254958950342 | 2026-12-16 |
| 15 | **U** Extra brass reducers (one additional organ splice) | as #4, variant **UNVERIFIED** | 2 | 5.77 | 11.54 | eBay AU | https://www.ebay.com.au/itm/920242647736 | 2026-12-16 |
| | | | | **Recommended total (L + 11–13)** | **250.65** | | | |
| | | | | **Full total (L + all U)** | **288.68** | | | |
| A1 | ALT: rigid mains, exact 12 mm ID | Acrylic 12 ID × 16 OD × 1000 mm, 4-pack (replaces #11; needs Pope 13 mm vinyl, $29.41, instead of #3) | 1 | 53.57 | 53.57 | eBay AU | https://www.ebay.com.au/itm/396581901524 | 2026-12-16 |
| A2 | ALT: tougher rigid mains | Polycarbonate 10 ID × 12 OD × 350 mm (4+ at $12.58 each) | 5 | 14.80 | 74.00 | eBay AU | https://www.ebay.com.au/itm/860128692076 | 2026-12-16 |
| A3 | ALT: fallback pump (AU stock) | Core CE10149 12 V peristaltic, 19–100 ml/min, 3 × 5 mm tube | 1 | 20.65 | 20.65 | Core Electronics | https://core-electronics.com.au/peristaltic-pump.html | 2026-12-16 |
| A4 | ALT: cheapest pump | Generic 12 V DC dosing peristaltic pump (Buy 1 price) | 1 | 19.59 | 19.59 | eBay AU | https://www.ebay.com.au/itm/127293817541 | 2026-12-16 |
| A5 | ALT: upgrade stepper pump | Kamoer KPHM400 24 V stepper, 400 ml/min (dimensions **UNVERIFIED**) | 1 | 70.50 | 70.50 | Amazon AU | https://www.amazon.com.au/dp/B0CJ2P5343 | 2026-12-16 |
| A6 | ALT/S: stepper driver for A5 | Adafruit TMC2209 stepper driver breakout | 1 | 17.05 | 17.05 | Core Electronics | https://core-electronics.com.au/adafruit-tmc2209-stepper-motor-driver-breakout-board.html | 2026-12-16 |
| A7 | S: DC pump driver | Makerverse Motor Driver 2 Channel, recommended by Core for CE10149 (exact product page not captured) | 1 | 6.60 | 6.60 | Core Electronics | https://core-electronics.com.au/peristaltic-pump.html | 2026-12-16 |
| A8 | ALT: flush water, small | Flashlube Distilled Water 1 L | 1 | 7.49 | 7.49 | Supercheap Auto | https://www.supercheapauto.com.au/search?q=distilled%20water | 2026-12-16 |
| A9 | ALT: clamp assortment | Kinetic 30-piece 6–29 mm hose clamp set | 1 | 14.95 | 14.95 | Bunnings | https://www.bunnings.com.au/search/products?q=hose%20clamp | 2026-12-16 |
| A10 | Optional tool | EK HD Tube Reamer | 1 | 21.00 | 21.00 | PC Case Gear | https://www.pccasegear.com/products/41819/ek-hd-tube-reamer | 2026-12-16 |
| X1 | Spare pump tube | Kamoer BPT pump tube, 3 × 5 mm, 1 m: **price UNVERIFIED** | 1 | UNVERIFIED | – | eBay AU | https://www.ebay.com.au/itm/237182559782 | 2026-12-16 |
| X2 | Fill syringe 50–60 ml | **UNVERIFIED**: no listing researched | 1 | UNVERIFIED | – | UNVERIFIED | UNVERIFIED | – |
| X3 | Flat-type pump (possible 30 mm fit) | "12V Peristaltic Pump Mini Water Pump Flat Type 2×4mm": **price and dimensions UNVERIFIED** | 1 | UNVERIFIED | – | eBay AU | https://www.ebay.com.au/itm/267869775292 | 2026-12-16 |
| P1 | Printed parts (dual-bore clamps, flange collars, cut jig, wet pod, drip gutter, TPU liners/grommets) | PETG + TPU 95A from builder's stock | – | 0 (filament on hand) | 0.00 | Builder | – | – |

**Totals exclude:**
- Delivery not shown on the listing. Expect $0–$12 per eBay seller; Core standard shipping is $7+.
- Items marked UNVERIFIED.
- The board slot cut, which Bunnings cutting service may charge for: **UNVERIFIED**.

**Most cost-effective build:** the lean set (#1–10, $159.38). Add #11 rigid acrylic ($49.22) if the budget allows the "pipe highway" look, and #12 mini clamps if the joints near moving parts are close to visitors.
