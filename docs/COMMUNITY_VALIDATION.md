# COMMUNITY WISDOM VALIDATION — *HUMAN ON DISPLAY* (Worker W22)

**Date:** 2026-12-16  
**Scope:** Real-world maker, forum, conservation, and peer-reviewed validation of the 9 highest-risk design decisions across `research/*.md`, `cad/*/*.md`, `firmware/human_on_display/`, and `docs/DECISIONS.md`.  
**Skepticism Policy:** Every claim is tagged with its evidence quality. Where community data contradicts our current design, the conflict is flagged explicitly rather than rationalised away.

### Source Quality Legend
| Tag | Meaning |
|---|---|
| `[Tested — peer-reviewed]` | Controlled academic / laboratory test with measured failure data |
| `[Tested — manufacturer]` | Published vendor lab test data (e.g. Masterflex, Smooth-On, Rolatec) |
| `[Tested — maker benchmark]` | Reproducible maker measurement, oscilloscope trace, or audio recording |
| `[Community consensus]` | Convergent pattern across multiple independent forum/builder reports |
| `[Anecdote]` | Single user report — useful warning signal, not a guarantee |
| `[Inference]` | Engineering extrapolation from verified data to our specific operating point |

---

## 1. TPU 95A Printed Bellows Fatigue Life & Print Orientation

### Our Current Design
- `cad/pneumatics/PNEUMATICS.md`: `A01_lung_bellows_tpu.stl` printed **upright (vertical axis)** on Bambu Lab A1 Mini in **TPU 95A**, `1.2 mm` wall, **7 accordion pleats** (`6.0 mm` pleat depth, `42.9°` overhang, support-free), `108 mm` extended → `64 mm` compressed (**`44 mm` stroke = 40.7% axial compression**).
- Operating pressure: `0.65–1.0 kPa` nominal (Shore 00-30 lungs), `3.5 kPa` worst-case (`0.01–0.035 bar`).
- Expected duty: Continuous breathing for months. At ~10–15 breaths/min over 12 h/day, that is **7,200–10,800 cycles/day (~216,000–324,000 cycles/month)** `[Inference]`.

### Community & Tested Evidence
1. **Peer-reviewed FFF TPU bellows fatigue data:** Torzini et al. (2024), *Int. J. Adv. Manuf. Technol.* ([Springer Open Access](https://link.springer.com/article/10.1007/s00170-024-14216-0)) `[Tested — peer-reviewed]` fatigue-tested FFF-printed TPU pneumatic bellows actuators to failure:
   - Printed TPU bellows averaged **6,410 cycles** to failure at **3 bar** (outperforming cast silicone bellows, which averaged 3,439 cycles at 1 bar).
   - *Relevance:* Our pressure is ~100× lower (`0.01–0.035 bar`), so pressure-induced hoop stress is negligible compared to Torzini et al. However, our bellows still undergoes **high mechanical bending strain at the fold roots** (~6.3 mm compression per pleat on a 6 mm pleat depth) over **hundreds of thousands of cycles**, well beyond the ~6k–10k regime where published FDM TPU data exists `[Inference]`.
2. **Print orientation & vertex delamination:** KapyCAD ([Accordion & Bellows Guide](https://kapycad.com/en/academy/joints/accordion-bellows)) and Techbloat ([3D Printed TPU Bellows](https://www.techbloat.com/3d-printed-tpu-bellows-with-pla-interface-layers.html)) `[Community consensus]`:
   - **Print with axis vertical (perpendicular to bed)** so folds form continuous circular perimeters and bending does not peel layers apart across the seam.
   - Keep fold overhangs **≤ 45°** (our `42.9°` passes).
   - **Failure mode:** Crescent cracks and layer-line splitting initiate at **thin/sharp fold vertices**, and TPU exhibits **hysteresis and creep** (loses free length / return stiffness over time under sustained cycling).
   - Print walls as **100% continuous perimeters (zero infill gaps)** and place the Z-seam away from high-flex fold roots.
3. **Bambu Lab TPU 95A overhang & stiffness reality:**
   - Bambu Lab Forum ([TPU Overhang Issues](https://forum.bambulab.com/t/print-help-needed-tpu-overhang-issues/193741)) `[Anecdote]`: A user printing `0.8 mm` wall TPU 95A HF bellows suffered overhang defects even after 18 h filament drying. Our `1.2 mm` wall (3× 0.4 mm perimeters) is more forgiving, but drying TPU before printing is mandatory in humid Brisbane air.
   - GoodPrints3D ([Filament for Dust Boots / Bellows](https://www.goodprints3d.com/blogs/3d/best-filament-for-joystick-dust-boots-tpu-95a-soft-tpu-tpe-or-tpc)) `[Community consensus]`: Thick TPU 95A walls noticeably raise operating force and can restrict full travel (our `PNEUMATICS.md` §2.4 explicitly marks TPU pleat resistance `4.5–6.0 N` as `NEEDS PHYSICAL TEST`).

### Verdict: **PARTIALLY CONTRADICTS (HIGH RISK)**
- **Confirmed:** Upright vertical print orientation, `42.9°` support-free overhang, and `1.2 mm` all-perimeter walls match best practice.
- **Contradicted / Unproven:** Expecting a single 7-pleat TPU 95A bellows at 41% compression to run continuously for months (>200k cycles/month) without fold-root cracking or creep is **unvalidated** — real-world FDM TPU bellows are treated as wear items unless cycle-tested.

### Concrete Mitigations
1. **Treat `A01` as a quick-swap consumable cartridge:** Ensure top/bottom cuffs use tool-free clamps or removable M3 clips so a worn bellows swaps in 5 minutes; print 2 spares (~A$1.50 filament each).
2. **Soften fold-root geometry:** Add ≥1.5 mm internal/external fillet radii at every pleat apex (eliminate sharp V-creases), and if torque/travel allows, add 1–2 extra pleats or trim stroke slightly to reduce strain per fold.
3. **Firmware sleep/idle duty-cycling:** Slow breathing dramatically (or pause in `DEEP_IDLE` / overnight schedule when room is empty >30 min) — cuts annual flex cycles by **3–5×**.
4. **Mandatory Phase 0 bench test:** Cycle the first A1 Mini print 500–2,000 times on the bench, then inspect fold roots under bright light and repeat a soap-bubble airtightness check.

---

## 2. 3D-Printed Gear Noise in Practice

### Our Current Design
- `cad/gears/GEARMAP.md` & `research/mechanical.md`: 65 gears across 3 planes (`56 active`, `8 static`), **`m = 2.0–2.5 mm` herringbone (±20° helix)**, `0.16 mm` layers, 4 walls, `0.15 mm` elephant-foot compensation, **Super Lube PTFE grease** (or CRC 808 silicone spray), TPU motor isolation mounts, running at `4–15 RPM`.
- Note an internal inconsistency between docs: `research/mechanical.md` specifies `0.15 mm` CAD backlash, while `cad/gears/GEARMAP.md` implements `~0.31 mm` total mesh backlash (`0.20 mm` tooth thinning + `+0.15 mm` centre distance).

### Community & Tested Evidence
1. **Herringbone vs spur noise & strength:**
   - How To Mechatronics / Hackaday ([Ultimate Guide to 3D Printed Gears](https://howtomechatronics.com/how-it-works/how-to-3d-print-gears-the-ultimate-guide/); [Hackaday summary](https://hackaday.com/2024/06/12/studying-the-finer-points-of-3d-printed-gears/)) `[Tested — maker benchmark]`: Confirms spur gears suffer sudden line-contact impact loading (loudest), while herringbone gears spread load gradually over multiple teeth and cancel axial thrust. Recommends **5 walls** and **≥35% infill**.
   - The Hobby-Machinist ([Mini Lathe Herringbone Gears](https://www.hobby-machinist.com/threads/mini-lathe-headstock-herringbone-gears.85854/)) `[Tested — audio recording]`: Side-by-side MP4 audio recordings confirm 3D-printed herringbone gears are audibly quieter than printed spur gears on the same drive.
2. **Material wear & lubrication:**
   - Chief Delphi FRC Robotics ([Best Settings for 3D Printing Gears](https://www.chiefdelphi.com/t/best-settings-for-3d-printing-gears/483042)) `[Community consensus]`: Teams report **PLA is rigid but wears noticeably faster** and deforms at lower temperatures; **PETG** (or nylon) is significantly more durable for driven gears/pinions. Lubricating with PTFE/silicone grease materially reduces friction and noise.
3. **Real dominant noise source (Acoustic Coupling):**
   - Reddit r/3Dprinting (`Noisy N20 DC motors`, cited in `research/electronics.md` §4.1: `https://www.reddit.com/r/3Dprinting/comments/1v5t7do/noisy_n20_dc_motors/`) `[Anecdote / Community consensus]`: Bench-quiet N20 motors jumped to **>50 dB** once clamped into a rigid 3D-printed housing that acted as a speaker; gripping only at the shaft collar and end-cap with soft isolation fixed it.
   - *FDM vs Resin note:* While SLA resin produces smoother flanks with less stair-stepping, our builder has **no resin printer** and standard SLA resins are brittle under continuous gear wear; FDM `m = 2.0 mm` at `0.16 mm` layers + PTFE grease at `<15 RPM` is proven quiet enough for living spaces `[Community consensus]`.

### Verdict: **CONFIRMS** (with 2 minor refinements)
Our herringbone `m = 2.0–2.5 mm` + PTFE grease + TPU motor isolation + low RPM (`4–15 RPM`) architecture aligns squarely with community best practice.

### Concrete Mitigations
1. **Print all motor pinions and high-load Train M1/M2 gears in PETG** (not PLA) for better wear resistance and Brisbane summer heat tolerance; matte PLA is fine for lightly loaded outer idlers and static jammed gears.
2. **Reconcile backlash (`0.15 mm` vs `0.31 mm`) using `print/fit_test_kit/`:** Test the `01_gear_mesh_test` coupon on the A1 Mini before batch-printing 56 gears. `0.31 mm` backlash prevents binding on slow steady trains, but on intermittent/missing-tooth gears it can introduce a light *clack* on re-engagement.
3. **Keep Z-seams off tooth flanks** (Scarf Joint or aligned to bore/root valley) and **enforce 20+ kHz ultrasonic PWM** on all DC motors.

---

## 3. Animatronic Eye Servo Jitter & Buzz (Auto-Detach Validation)

### Our Current Design
- `research/electronics.md`, `cad/eyes/EYES.md`, `firmware/human_on_display/servo_mgr.h`:
  - **PCA9685** 16-ch I2C PWM driver, **Feetech FS90MG** (metal-gear 9g micro) ×13 + **MG996R** ×1 (ribcage).
  - Bulk capacitance: `1000–2200 µF` per servo power bank.
  - Firmware (`servo_mgr.h`): angle deadband (`servo_deadband_deg`) + slew-rate limiting + **auto-detach (`hal.setServoPulseUs(i, 0)`)** after `servo_detach_ms`.

### Community & Tested Evidence
1. **External PCA9685 + common ground + bulk capacitors + end-stop margins:**
   - Adafruit Forums ([Buzzing Servo, Capacitors & Common Ground](https://forums.adafruit.com/viewtopic.php?t=150531)), Raspberry Pi Forums ([MG90S + PCA9685 buzzing](https://forums.raspberrypi.com/viewtopic.php?t=161916)), ElectricalFlux ([Animatronic Eye Wiring](https://electricalflux.com/mcu-projects/arduino-animatronic-eye-mechanism-wiring-code)), Bluegrays ([Servo Jitter Fix](https://bluegrays.com/en/blog/servo-jitter-fix-arduino)) `[Community consensus]`:
     - Offloading PWM to PCA9685 eliminates MCU interrupt pulse jitter.
     - Rule of thumb for bulk capacitance: **`n × 100 µF`** (i.e. `1600–2200 µF` low-ESR electrolytic for a 14-servo board), wired with heavy direct power leads (not through thin header pins) and a solid common ground.
     - Never command servos into physical end-stops (keep within `5°–175°` or calibrated `min_us..max_us`) — pushing against a hard stop causes loud buzzing and rapid overheating.
2. **CRITICAL GOTCHA — Auto-Detach (`pulse_us = 0`) Does NOT Silence All Servos!**
   - Pololu Engineering Blog ([Servo Control Interface in Detail](https://www.pololu.com/blog/17/servo-control-interface-in-detail)) `[Tested — oscilloscope/manufacturer]`:
     > *"A nice feature of this general operation of **analog servos** is that if you stop sending pulses, the servos will stop trying to hold a position and effectively turn off... **some digital servos continue holding the most recent position even if the control signal goes away**, and other digital servos turn off. As usual with RC products, this behavior is not documented."*
   - Adafruit Support (`adafruit_support_bill`, [PWM Controller: "detach" servos?](https://forums.adafruit.com/viewtopic.php?t=174741)) `[Community consensus — vendor support]`:
     > *"Most servos will stop seeking or holding position when the control pulse goes away. **But we've seen some recent batches of Tower servos that behave differently and will continue to maintain the last commanded position until completely powered down.**"*
   - In that same thread, users who hit non-detaching servos had to add a **MOSFET power switch on the servo V+ rail** to truly silence them.
3. **Loaded-axis droop caveat:**
   - Raspberry Pi Forums (`mikerr`, [t=161916](https://forums.raspberrypi.com/viewtopic.php?t=161916)) `[Community consensus]`: Detaching holds position *only* if the linkage has negligible restoring load. On eye pushrods, gearbox friction holds well; on the **MG996R ribcage tighten** (if squeezing elastic silicone) or a spring-loaded cam, detaching will let it relax/droop back.

### Verdict: **PARTIALLY CONTRADICTS (CRITICAL BENCH-TEST GATE)**
Our PCA9685 + deadband + slew-rate + bulk capacitor + auto-detach strategy **is** what experienced animatronics builders do — **but** relying solely on `pulse_us = 0` without bench-testing the exact servo batch (and without a V+ MOSFET fallback) risks a wall of 13 buzzing servos if Feetech FS90MG or clone MG90S batches use digital hold-on-signal-loss ICs.

### Concrete Mitigations
1. **Buy & test ONE Feetech FS90MG first (Phase 0):** Verify on PCA9685 that `pulse_us = 0` makes the shaft go immediately silent and back-drivable before buying the remaining 12.
2. **Add a P-channel MOSFET high-side switch on the 6V servo rail** (~A$2–4, controlled by 1 ESP32 GPIO) so firmware can guarantee 0 dB / 0 mA silence during `DEEP_IDLE`, sleep hours, or thermal faults regardless of servo IC quirks.
3. **Disable auto-detach on loaded channels** (or use an over-centre/self-locking cam for the MG996R ribcage tighten so it holds squeezed with zero holding torque).

---

## 4. Platinum Silicone (Ecoflex) Casting Against 3D-Printed PLA Moulds

### Our Current Design
- `research/materials.md` §1.5: Cast **Smooth-On Ecoflex 00-30** directly in FDM **PLA/PETG** moulds; run a mandatory **10 g test patch**; if inhibited, seal with 2–3 thin coats of **Rust-Oleum Clear acrylic spray** (dry 24 h) and re-test; release with **Ease Release 200** or 1:3 **Vaseline + mineral turpentine**.

### Community & Tested Evidence
1. **FDM PLA vs SLA UV Resin:**
   - Smooth-On KB #46 ([Cure Inhibition](https://support.smooth-on.com/knowledgebase.php?article=46)) and Smooth-On FAQ #210 ([3D Printed Models](https://www.smooth-on.com/support/faq/210/)) `[Manufacturer data]`:
     - SLA UV photopolymer resins are the notorious platinum-silicone killers (requiring IPA wash + soap wash + 6+ hours UV/heat post-cure).
     - FDM **PLA and PETG** are non-porous thermoplastics that **do not inherently poison platinum silicone**, *however* Smooth-On explicitly lists *"certain 3D-printed resins and PLA/PETG"* as modern causes of inhibition — specifically due to **filament colourants/additives, automotive filler primers, or under-cured smoothing epoxies**.
2. **Tested Sealer Wins & Traps:**
   - Smooth-On Official Sealer & Release Reference Guide ([smooth-on.com/page/sealers-releases](https://www.smooth-on.com/page/sealers-releases/)) `[Manufacturer data]`:
     - Recommends **XTC-3D** (fully cured) or **clear acrylic spray** + **Ease Release 200** for FDM PLA/ABS prints.
     - **EXPLICIT WARNING #1:** ***"Don't Use Shellac! – shellac contains alcohol and the rubber will bond to the model."*** (Despite occasional forum posts suggesting shellac, Smooth-On explicitly forbids it.)
     - **EXPLICIT WARNING #2:** ***"Don't wipe model down with alcohol prior to applying silicone rubber."*** (Residual IPA causes inhibition/bonding; wash with dish soap + water and dry completely instead.)
   - Formlabs Community Forum (`gmoneyphx`, [Platinum Silicone / Ecoflex 00-20 Test](https://forum.formlabs.com/t/platinum-silicone-grey-v4-good-results/28011)) `[Tested — maker benchmark]`:
     - Smooth-On support identified **Ecoflex 00-20** as one of the *most* inhibition-sensitive platinum silicones (Ecoflex 00-30 is in the same family).
     - **Inhibit-X trap:** Inhibit-X prevented cure inhibition, **but caused the silicone to bond permanently ("STUCK to the point of being useless")** to the mould! Skip Inhibit-X for PLA.
   - Formlabs Forum ([Mold Making Help](https://forum.formlabs.com/t/posting-again-mold-making-help/15726)) `[Community consensus]`: If a mould *is* inhibited, **spray acrylic clear coat** (e.g. Krylon Crystal Clear / Rust-Oleum Clear) or automotive sandable primer + Ease Release 200 creates an effective physical barrier — always verified by checking whether the mixing cup cured while the mould face stayed tacky.

### Verdict: **CONFIRMS** (with 3 concrete guardrails)
Our `research/materials.md` workflow (FDM PLA + 10 g test patch + clear acrylic spray barrier if needed + Ease Release 200 or Vaseline/turps) is **fully validated**.

### Concrete Mitigations
1. **Print moulds in plain/natural or standard white/grey PLA (or PETG)** — avoid silk, matte, glow-in-the-dark, or wood-fill PLAs whose mystery additives are far more likely to inhibit Ecoflex.
2. **Never use shellac, Inhibit-X, or an IPA wipe right before pouring** (wash moulds with dish soap + water, dry thoroughly). Note: IPA scrubbing is still required *after* demoulding cured silicone before painting, just never on the mould before pouring.
3. **Keep the 10 g test-patch rule mandatory** on a scrap printed from the exact same spool + sealer coat.

---

## 5. Peristaltic Pump Noise & Continuous-Duty Tube Life

### Our Current Design
- `research/fluids.md` & `cad/hydraulics/HYDRAULICS.md`:
  - Primary: **Kamoer KPHM100** 12 V brushed DC (`$35.73`, 3×5 mm tube, 3 rollers); Fallback: Core CE10149 (`$20.65`); Upgrade: Kamoer KPHM400 24 V stepper + TMC2209 (`$87.55`).
  - Timed PWM heartbeat bursts (20+ kHz PWM, 50–100 ms soft-start ramp); mounted on TPU 95A hourglass grommets inside a foam-lined wet pod.

### Community & Tested Evidence
1. **Continuous-duty tube life (PharMed BPT vs Silicone):**
   - Reef2Reef ([Versa or Kamoer for Calcium Reactor](https://www.reef2reef.com/threads/versa-or-kamoer-for-calcium-reactor.890343/); [Dosing Pump Tube Life Time](https://www.reef2reef.com/threads/dosing-pump-tube-life-time.972914/)) `[Community consensus]`:
     - **Kamoer (PharMed BPT tubing):** Lasts **6 months** at continuous `45–50 mL/min`, and **1–2 years** at slow/intermittent dosing (`1–7 mL/min`). Multiple reefkeepers call Kamoer *"built like a tank"* (one reports a 6-year-old 4-head unit).
     - **Versa / Tygon / generic silicone:** Fails, flattens, or leaks in **~3 months** (or less).
   - VWR / Masterflex & Cole-Parmer ([Tubing Life Technical Data](https://www.vwr.com/us/en/support/tech-articles/masterflex/tubing-life-tech-data); [PharmTech Interview](https://www.pharmtech.com/view/preventive-maintenance-single-use-tubing-peristaltic-pumps)) `[Tested — manufacturer]`:
     - Standard **silicone** pump tubing lasts only **~125–200 hours** (biopharm formulations 200–1,000 h) in continuous duty — **less than 2 weeks of 24/7 running!**
     - **PharMed BPT / Norprene** thermoplastic elastomer tubing lasts **1,000 to several thousand hours**.
2. **Noise reality & proven quieting tricks:**
   - Reef2Reef (`Sean Clark`, [t=890343](https://www.reef2reef.com/threads/versa-or-kamoer-for-calcium-reactor.890343/)) `[Anecdote]`: Kamoer continuous-duty pumps **get noticeably loud above 40–50 mL/min**; staying well below 40 mL/min keeps them living-room quiet.
   - Rolatec Pump ([Peristaltic Tubing Options](https://rolatecpump.com/peristaltic_tubing_distributors.htm)) `[Tested — manufacturer]`:
     - Applying **PTFE synthetic grease** (Super Lube — already in our BOM!) along the inside of the pump hood/rollers **increased silicone tube life by +60%** (`125 h → 200 h`) and reduces roller-on-tube squeak.
     - **Tube-indexing maintenance trick:** Sliding the pump tube a few centimetres forward every few months shifts roller fatigue to a fresh section of tubing.
3. **Brushed DC Motor Brush-Life Warning (KPHM100 / CE10149):**
   - `KPHM100` and `CE10149` use small **brushed DC gearmotors**. While Reef2Reef's 6-year Kamoer stories mostly involve **stepper-driven** FX-STP/X1 Pro T models, cheap brushed DC dosing pumps suffer brush wear in **500–2,000 hours** of continuous operation `[Inference / Manufacturer data]`.

### Verdict: **CONFIRMS** Kamoer choice, **SHARPENS** tube & motor-life rules
- Our Kamoer brand preference, TPU isolation, foam wet pod, and pulsed heartbeat bursts are **confirmed**.
- **Critical gap to close:** Plain silicone tubing must **NEVER** be used inside the pump head (only in the static/pulsing visible arteries); the pump head **MUST** run **PharMed BPT** tubing, greased lightly with Super Lube PTFE, with a scheduled **6–12 month inspection/swap** and overnight sleep shutoff to preserve brushed motor life.

### Concrete Mitigations
1. **Verify Kamoer KPHM100 ships with BPT/PharMed tubing** (not plain silicone) and buy **1 spare BPT pump tube / snap-in head** at purchase time (~A$10–15).
2. **Grease the pump rollers/track** with a whisper-thin smear of Super Lube PTFE synthetic grease (already in BOM).
3. **Keep pump speed < 35–40 mL/min equivalent** and **stop the pump during overnight/empty-room sleep** (extends both tube life and brushed DC motor life by 3–5×).
4. **If budget expands later (Phase 2):** Upgrade to a **stepper-driven Kamoer head + TMC2209** for true brushless longevity and near-silent operation.

---

## 6. Faux-Blood Aging Durability (Fading, Yellowing & Permanent Recipes)

### Our Current Design
- `research/materials.md` §3: Zero food/syrup ingredients. Dual-surface system:
  - **On flexible silicone:** Selleys Clear Glass acetoxy silicone + mineral turpentine + **alizarin crimson** + burnt umber + black artist oil paint.
  - **On rigid gears/board/frame:** Kmart acrylics (matte dried blood) + **Tamiya X-27 Clear Red** (or Reeves Gloss Gel Medium + crimson/black acrylic) for fresh wet gloss.

### Community & Tested Evidence
1. **Permanent prop/haunt blood consensus:**
   - Halloween Forum ([Permanent Fake Blood](https://www.halloweenforum.com/threads/permanent-fake-blood.207022/); [Keep Blood From Fading](https://www.halloweenforum.com/threads/keep-blood-from-fading.207620/)) and RPF ([Latex Mask Blood](https://www.therpf.com/forums/threads/looking-for-information-on-latex-mask-blood.358177/); [Dried Blood for Wooden Props](https://www.therpf.com/forums/threads/please-help-how-to-make-dried-blood-for-wooden-props.152735/)) `[Community consensus]`:
     - The US haunt industry gold standard is **Pale Night Perma-Blood** (waterproof, flexible, tack-free, stays glossy red for years), **but** it is US-domestic shipping only / expensive to import to Australia.
     - Outside the US, prop makers overwhelmingly use **Tamiya X-27 Clear Red** darkened with a touch of black/brown ink or enamel, and **Liquitex / acrylic Gloss Gel Medium + acrylic paint** — confirming our exact `materials.md` rigid-surface recipe!
     - **Epoxy yellowing warning:** RPF builders (`hydin`, [t=152735](https://www.therpf.com/forums/threads/please-help-how-to-make-dried-blood-for-wooden-props.152735/)) explicitly note that hardware-store 2-part epoxy **yellows over time** (acceptable inside dark brown-red clotted blood on jammed gears, bad over pale flesh or eyeballs).
2. **CRITICAL PIGMENT CATCH — Alizarin Crimson Fading:**
   - Master Oil Painting ([Will Alizarin Crimson Fade?](https://www.masteroilpainting.com/will-alizarin-crimson-fade-should-i-be-worried-whats-a-good-alternative/)) and Bruce MacEvoy's Handprint Lightfastness Tests ([handprint.com](https://www.handprint.com/HP/WCL/litetest.html)) `[Tested — artist/conservation benchmarks]`:
     - Traditional **Alizarin Crimson (PR83)** is **notoriously fugitive** — it fades toward pale pinkish-white under UV and indoor lighting, especially in thin translucent glazes (exactly how we paint silicone flesh!) and can crack over years.
     - Cheap student paint sets (like the $8 Royal & Langnickel oil set or $8 Kmart acrylics) often use fugitive dye-lakes for crimson, whereas **Quinacridone Crimson / Permanent Alizarin Crimson (PV19 / PR177)** and **Iron Oxide Reds / Burnt Umber (PR101 / PBr7)** are ASTM I lightfast for decades.

### Verdict: **MOSTLY CONFIRMS** (1 concrete pigment fix)
- **Confirmed:** Zero syrup/food-dye, Tamiya X-27 Clear Red + black/brown, Gloss Gel Medium + acrylic, and acetoxy silicone + oil paint for flexible organs are all battle-tested permanent prop techniques.
- **Contradicted:** Using traditional **Alizarin Crimson (PR83)** (or unverified fugitive red from a $8 student oil set) for translucent silicone glazes risks fading under Brisbane indoor daylight over 1–2 years.

### Concrete Mitigations
1. **Swap Alizarin Crimson (PR83) → Permanent Alizarin Crimson (PV19) or Quinacridone Red + Burnt Umber (PBr7)** for the silicone oil-paint glazes (a single artist-grade tube costs ~A$8–12 and lasts the whole build).
2. **Keep the installation out of direct sunlight** (even indirect Brisbane window UV fades budget reds and accelerates acrylic/epoxy yellowing).
3. **Restrict 5-minute epoxy** strictly to dark brown-black clotted blood on static jammed gears (where yellowing is invisible); use **Tamiya X-27** or **acrylic Gloss Gel Medium** (non-yellowing) everywhere else.

---

## 7. mmWave Presence Sensors (HLK-LD2450 / Ai-Thinker Rd-03D) in Real Projects

### Our Current Design
- `docs/DECISIONS.md` & `research/electronics.md`: **HLK-LD2450** primary (firmware parser already implemented), **Rd-03D** documented alternative; 24 GHz UART at `256000 baud`; mounted at front face behind thin PLA/fabric (not behind metal gears); firmware holds last target position for 5–10 s on dropouts.

### Community & Tested Evidence
1. **Detection through PLA, MDF, and walls:**
   - Home Assistant Community (`Protoncek`, [HLK-LD2450 Thread p.25](https://community.home-assistant.io/t/hlk-ld2450-initial-experiments-to-connect-to-homeassistant/578878?page=25)) `[Anecdote]`: `1 mm` PLA enclosure front plate produced **no noticeable range degradation**; keep the sensor PCB **flush/minimal gap** behind the cover to avoid internal reflections.
   - Lukas Wojcik ([What 24 GHz mmWave Sees Through the Wall](https://www.lukaswojcik.com/blog/en/smart-home/what-24-ghz-mmwave-radar-sees-through-the-wall/)) `[Community consensus / technical]`: 24 GHz passes through **thin dry wood/MDF, plasterboard, and plastic** with some attenuation — which is a **double-edged sword**: it can see *through* thin interior plasterboard walls into an adjacent hallway/room and false-trigger! **Metal, foil wrap, and conductive/metallic paints block or reflect 24 GHz.**
2. **False triggers, ghost targets & Rd-03D sentinel bug:**
   - Home Assistant Community (`DZ8888`, [HLK-LD2450 Thread p.24](https://community.home-assistant.io/t/hlk-ld2450-initial-experiments-to-connect-to-homeassistant/578878?page=24)) `[Community consensus]`: LD2450 in **multi-target mode** occasionally produces **persistent ghost targets** in empty rooms; some users switch to single-target mode or filter stationary/erratic ghost coordinates in software.
   - ESPHome PR #13146 ([Filter Rd-03D sentinel speed values](https://github.com/esphome/esphome/pull/13146), Jan 2026) `[Tested — code-level fix]`: On **Rd-03D** (not LD2450), noise slots output **sentinel speed values (`±256`, `±248`, `0 cm/s`)**, and the maintainer explicitly notes: *"This sensor is still absurdly sensitive and so may generate false detections based on (for example) the house it's attached to settling after a gust of wind."*
   - Home Assistant Community (`screek-workshop` & `ferbulous`, [p.3](https://community.home-assistant.io/t/hlk-ld2450-initial-experiments-to-connect-to-homeassistant/578878?page=3) & [post #410](https://community.home-assistant.io/t/hlk-ld2450-initial-experiments-to-connect-to-homeassistant/578878/410)) `[Community consensus]`: Ceiling/stand fans and blowing curtains can trigger 24 GHz mmWave; **zone boundaries (`X_min/X_max`, `Y_min/Y_max`)** and waist-height mounting reject pets (cats) and ceiling fans.
3. **Stationary person limitation:**
   - IOTTourChina ([LD2450 vs Rd-03D](https://www.iottourchina.com/guides/radar-type-multi-target-tracking/)) & Esp32.co.uk ([RD-03D Home Assistant](https://esp32.co.uk/rd-03d-esp32-multi-target-mmwave-home-assistant/)) `[Tested — technical docs]`: Both modules depend on **Doppler shift** (moving targets); a viewer standing completely frozen in front of the artwork will drop out — **directly confirming our 5–10 s hold-and-decay firmware design**.
4. **Artwork Self-Triggering Risk (Overlooked in Current Docs!):**
   - Because 24 GHz mmWave detects millimetre-scale vibration/motion (`https://www.iottourchina.com/guides/radar-dev-validation-checklist/`), **our own spinning gears, inflating silicone lungs, vibrating MDF board, and rear-cavity motors** can trigger the sensor via side-lobes, back-lobes, or mechanical vibration of the sensor PCB itself `[Inference]`.

### Verdict: **CONFIRMS** LD2450 primary + 5–10 s hold, **FLAGS 3 CRITICAL MOUNTING/FIRMWARE GAPS**

### Concrete Mitigations
1. **Front-face radome + rear RF shield + vibration decoupling:** Mount LD2450 flush behind a **`1.0 mm` unpainted / non-metallic PLA** cover (zero graphite/metallic paint!) on the front bezel with a clear `±60°` azimuth / `±35°` elevation view unobstructed by gears/pipes. Place a small grounded/isolated **aluminium-foil backing shield** behind the radar PCB (spaced 5 mm off the traces) to block back-lobes from rear motors/pump, and decouple the radar mount with a TPU gasket so board vibration doesn't shake the antenna.
2. **Firmware near-field & room-boundary gating:** Enforce **`Y_min ≥ 0.40 m`** (ignores anything on the artwork face) and **`Y_max ≤ room depth`** (prevents seeing through walls), plus a **2-frame / 200 ms persistence filter** and **single-target mode** (or speed/jump sanity check) to reject LD2450 ghost points.
3. **3-baseline room calibration (per IOTTourChina checklist):** Test (a) empty room fans off, (b) empty room with Brisbane ceiling fan ON + artwork motors running in test mode, (c) viewer walking & standing still — tune `Y_min/Y_max` and zone bounds before hanging permanently.

---

## 8. Wall-Mounting Heavy Art on Plasterboard (French Cleat Reality Check)

### Our Current Design
- `cad/structure/STRUCTURE.md` §3.1 & §4: Target mass **8–12 kg** (`914 × 610 × 90 mm`).
- Primary mount: **4× 150 mm 3D-printed PETG French cleat sections** (`french_cleat_wall_section.stl`, `french_cleat_piece_section.stl`) printed **"Flat on mounting face, 6 walls, ≥40% gyroid"**, through-bolted with M5 + fender washers through 9 mm MDF; wall-side into **2 timber studs** (450 mm AU spacing) or **4× metal toggle bolts / SnapToggles**; mandatory braided steel secondary safety tether. Optional metal cleat mentioned only for "12+ kg".

### Community & Tested Evidence
1. **CRITICAL CAD PRINT-ORIENTATION CONTRADICTION:**
   - KapyCAD ([French Cleat Engineering Guide](https://kapycad.com/en/academy/standards/french-cleat)) `[Tested — engineering analysis]`:
     > *"The force that breaks a printed cleat is the pull F, perpendicular to the wall, and it has to run in the plane of the layers: across the layers a part is weaker and breaks without warning... **Never lay it on its front face with the cleat growing out of the back: F tears the cleat off through the layers at its root.**"*
   - Our `STRUCTURE.md` §3.1 (`Flat on mounting face`) prints the cleat in the **exact orientation that puts pull-out tension directly across Z-layer delamination planes!**
2. **PETG Creep + Motor Vibration Failure Risk:**
   - Qidi Tech Print Lab ([PLA vs PETG Heavy Wall Hooks](https://qidi3d.com/blogs/print-lab/pla-petg-heavy-wall-hook-material-guide)) `[Tested — maker benchmark]`: PETG resists creep at 25–30 °C under 3 kg, **but exhibits noticeable creep above 40 °C** (unconditioned Brisbane summer wall / warm rear cavity!).
   - Bambu Lab Community Forum (`seannymurrs`, [Would PETG have worked better?](https://forum.bambulab.com/t/would-petg-have-worked-better/130412)) `[Anecdote — real crash]`: Wall-mounted 3D-printed brackets holding heavy load **catastrophically snapped after vibration** from a mounted AMS Lite propagated into the brackets — smashing the TV underneath! Our artwork has **4 motors + 14 servos + peristaltic pump** generating continuous micro-vibration over months.
3. **Plasterboard Anchor Consensus (10 mm AU Gyprock):**
   - AboutWallArt ([Weight Limits Guide](https://aboutwallart.com/blogs/news-articles-home-decor-inspiration/how-to-hang-wall-art-so-it-doesnt-fall-down)) & RedFlagDeals ([Heavy Mirror on Drywall](https://forums.redflagdeals.com/hanging-framed-mirror-drywall-1695525/)) `[Community consensus]`:
     - Always **weigh the finished piece on bathroom scales** before hanging and design to **70–80% of rated anchor capacity** to absorb vibration and wall settling.
     - **Stud screws** (50 kg+ each) and **metal SnapToggles / spring toggle bolts** (~25 kg each in plasterboard) are the proven standards; **never** use plastic push-in plugs, nail-in hooks, or adhesive strips above 5 kg.

### Verdict: **CONTRADICTS Printed PETG Cleat as Primary Mount (CRITICAL SAFETY ISSUE)**
- **Confirmed:** Stud-first + metal SnapToggles/toggle bolts + through-bolted M5 fender washers on MDF + secondary steel safety tether are **100% solid**.
- **Contradicted:** Hanging an **8–12 kg vibrating, liquid-containing artwork** on a **3D-printed PETG cleat** — especially one sliced flat on its mounting face — in a warm Brisbane room is an unnecessary catastrophic-drop risk when an **extruded aluminium interlocking French cleat / Z-clip costs ~A$15–25 at Bunnings** and drops straight into the exact same `12 mm` rear recess!

### Concrete Mitigations
1. **Promote the Aluminium French Cleat from "optional" to MANDATORY** for the full 8–12 kg build (e.g. 600 mm interlocking aluminium Z-clip / cleat from Bunnings, fits the `12 mm` recess in `STRUCTURE.md`).
2. **Fix `STRUCTURE.md` print orientation immediately** for any printed cleat used on the lightweight (<2 kg) Phase 0 study piece: print **on its side (bevel profile on the build plate)** so cantilever pull-out runs in the XY layer plane, never across Z layers.
3. **Weigh the finished piece** on bathroom scales before hanging and keep the secondary steel safety tether mandatory.

---

## 9. Long-Running Home Kinetic Art: Dust, Maintenance, Pets, Heat & Motor Life

### Community & Tested Evidence
1. **CRITICAL MOTOR-LIFE CATCH — Brushed N20 DC Gearmotors Last Only 200–500 Hours!**
   - MotorMicro / Keshuo Motor Datasheet ([N20 DC Motor Lifespan](https://www.motormicro.com/n20-dc-motor-lifespan-hours-durability-tips); [N20 Datasheet](https://www.motormicro.com/n20-motor-datasheet-complete-technical-specifications-and-applications-keshuo-motor)) and Dreaming of Robots ([DC Gear Motors & Steppers](https://dreamingofrobots.com/servo-guide/dcstep)) `[Manufacturer / technical data]`:
     - Generic **brushed N20 DC motors** have a typical brush life of **200–500 hours** under continuous duty (and manufacturers explicitly state: *"Can an N20 motor run 24/7? No, continuous operation shortens lifespan. Allow cooling breaks."*).
     - At 12 h/day, 300 hours is **just 25 days!**
     - By contrast, **28BYJ-48 steppers are brushless** (no commutator brushes to burn out; only plastic/metal gear wear, lasting thousands of hours at low speed), and **Pololu HPCB** (carbon-brush) micro metal gearmotors vastly outlast precious-metal-brush generic N20s.
   - *Design impact:* `docs/DECISIONS.md` and `cad/gears/GEARMAP.md` currently assign **generic N20 brushed DC motors** to continuous gear sub-trains (`M3`, `M4`) and **brushed JGA25-370** to `M1`/`M2`. Without duty-cycling or brushless/stepper drives, `M3`/`M4` will burn through brushes within 1–2 months!
2. **Dust, Humidity & Lubrication Schedules:**
   - Master kinetic sculptors **Arthur Ganson** ([23 Scraps Maintenance](https://arthurganson.wixsite.com/23-scraps/maintenance)) and **David C. Roy** ([Wood That Works Care](http://woodthatworks.squarespace.com/care-and-maintenance/)) `[Tested — decades of home installations]`:
     - **Dust** is the #1 gradual killer of open-gear kinetic art — builds up in grease and turns into abrasive paste. Schedule a **quarterly dry-brush/air-duster clean** and **4–6 month light re-oiling** of gear teeth, cam followers, and M4 guide rods with non-gumming PTFE lube (Super Lube / Tri-Flow). **Never use WD-40.**
     - **Humidity (Brisbane 60–80% RH):** Ganson notes steel rusts above 50% RH unless sealed — confirms our mandatory **stainless steel M4 shafts** and **Rust-Oleum Ultra Matt Clear** over rusted staples.
     - **Tacky silicone + dust:** Glossy acetoxy silicone organs will attract household lint; plan gentle damp lint-free wiping (water only, no solvents) every few months.
3. **Museum Conservation Wisdom for Long-Running Motors:**
   - Getty Conservation Institute (*Keep It Moving? Conserving Kinetic Art*, [PDF](https://www.getty.edu/publications/keepitmoving/downloads/RivencBek_KeepItMoving.pdf)) `[Tested — conservation literature]`:
     - Continuous gallery operation (~70 h/week) stresses hobby/commercial motors not rated for continuous duty.
     - Two universal conservation practices: **(a) presence-triggered / scheduled duty cycles** (rest when nobody is in the room!), and **(b) buying identical spare drop-in motors/servos up front** because cheap modules silently change specs or disappear from the market.
4. **Pets, Children & Guest Fingers:**
   - Exposed moving gears, glistening squishy silicone, and red liquid tubes are magnets for **cats** and curious fingers `[Community consensus]`.
   - Confirms our **printed slip-clutches** on motor pinions (`research/mechanical.md` §3) — prevents both pinched fingers and stripped gear teeth. Mount the piece **≥ 1.4 m off the floor** (above cat-jump / toddler reach), and use the firmware's **auto-idle / sleep mode** when unattended.
5. **Thermal Management in Brisbane Summers:**
   - Our `30 mm` rear cavity holds 4 motors, buck converters, pump, and ESP32. Keep the **2 bottom intake + 3 top exhaust chimney vents (`frame_horiz_vent.stl`)** completely clear of wall curtains/furniture, and keep the firmware's thermal throttling (`thermal_scale` in `servo_mgr.h`) active.

### Verdict: **CONTRADICTS Generic Brushed N20s for Continuous Duty (HIGH RISK); CONFIRMS Venting, Slip-Clutches & Maintenance Plan**

---

## Summary Table: DESIGN CHANGES RECOMMENDED

| Priority | Item | Current Design | Community Finding | Concrete Recommended Change | Affected Files | Est. Cost Impact (AUD) |
|---|---|---|---|---|---|---|
| **CRITICAL** | **8. Wall Mount Cleat** | 3D-printed PETG French cleat sliced flat on mounting face (`STRUCTURE.md`) | Flat orientation puts pull-out across weak Z-layers; PETG creeps >40 °C and vibrated printed brackets have crashed | **Use commercial 600 mm aluminium interlocking French cleat / Z-clip** (Bunnings) for full 8–12 kg build. Re-orient printed cleat *on its side* for Phase 0 study piece only. | `cad/structure/STRUCTURE.md`, `docs/BUDGET.md` | **+A$15–25** |
| **CRITICAL** | **3. Servo Auto-Detach** | Firmware relies solely on `pulse_us = 0` (`servo_mgr.h`) for 14 servos | Pololu + Adafruit confirm many digital/recent MG90S batches **ignore `pulse_us = 0` and keep holding/buzzing** until V+ is cut | **Bench-test 1× Feetech FS90MG** in Phase 0 for true detach. Add **P-ch MOSFET high-side switch** on 6V servo rail for guaranteed silence in sleep/idle. Don't detach loaded MG996R unless self-locking cam. | `research/electronics.md`, `firmware/human_on_display/servo_mgr.h` | **+A$2–4** |
| **HIGH** | **9. Continuous Motor Life** | Generic brushed **N20** DC gearmotors on continuous trains `M3`, `M4` | Generic brushed N20 brush life is only **200–500 hours** (~25 days at 12 h/day) | **Use brushless 28BYJ-48 steppers** (or carbon-brush Pololu HPCB) for continuous light trains, AND add **firmware `DEEP_IDLE`/sleep mode** (stop continuous trains & pump when room empty >15–30 min). Buy 1–2 spare motors up front. | `docs/DECISIONS.md`, `cad/gears/GEARMAP.md`, `firmware/` | **A$0 to -A$15** (28BYJ-48 is cheaper than N20!) |
| **HIGH** | **1. TPU 95A Bellows Fatigue** | Single 7-pleat TPU 95A bellows at 41% stroke running continuously for months | Peer-reviewed FFF TPU bellows averaged 6,410 cycles (at 3 bar); sharp fold vertices crack/creep under >200k cycles/month | Make `A01` a **quick-swap cartridge** (print 2 spares), add **≥1.5 mm fold-root fillets**, enforce **sleep/idle breathing pause** in firmware, and run **500–2,000 cycle Phase 0 bench test**. | `cad/pneumatics/PNEUMATICS.md`, `firmware/` | **+A$3** (spare TPU prints) |
| **HIGH** | **7. mmWave Self-Trigger & Ghosts** | LD2450 on front face behind thin PLA; multi-target parser | Own moving gears/lungs & board vibration can self-trigger 24 GHz; LD2450 multi-target spawns ghost points; radar sees through plasterboard | Mount LD2450 flush behind **1 mm unpainted non-metallic PLA** + **rear aluminium-foil RF shield** + TPU vibration gasket; add **`Y_min ≥ 0.40 m`**, **`Y_max ≤ room depth`**, and **ghost-target persistence filter** (or single-target mode). | `research/electronics.md`, `firmware/human_on_display/radar.h`, `cad/structure/` | **A$0** (household foil + firmware) |
| **HIGH** | **5. Peristaltic Pump Tube & Noise** | Kamoer KPHM100 brushed DC; tube type/lube/maintenance schedule not locked | Plain silicone pump tube fails in 125–200 h; **PharMed BPT** lasts 6–12 mo; PTFE grease extends life +60%; Kamoer loud >40–50 mL/min | Lock **PharMed BPT** tubing inside pump head (+ 1 spare head/tube), lightly **grease rollers with Super Lube PTFE**, cap flow `<35 mL/min`, stop pump during overnight sleep. | `research/fluids.md`, `cad/hydraulics/HYDRAULICS.md` | **+A$10–15** (spare BPT tube) |
| **MEDIUM** | **6. Fake Blood Lightfastness** | Traditional **Alizarin Crimson** oil paint in silicone blood glazes (`materials.md`) | Traditional Alizarin Crimson (PR83) is **fugitive** (fades in indoor light, especially thin glazes); 5-min epoxy yellows | Replace with **Permanent Alizarin Crimson (PV19) / Quinacridone Red** + Burnt Umber; restrict 5-min epoxy strictly to dark clotted jammed gears; mount out of direct sun. | `research/materials.md` | **+A$8–12** (1 artist tube) |
| **MEDIUM** | **4. PLA Mould Inhibition Guardrails** | PLA mould + 10 g test + clear acrylic spray if needed | Smooth-On explicitly forbids **shellac** and **pre-pour IPA wipes**; Inhibit-X glues silicone to moulds; silk/matte PLA additives inhibit more | Print moulds in **natural/white/grey standard PLA or PETG**; add explicit **"NO shellac, NO Inhibit-X, NO pre-pour IPA"** warning to fabrication docs. | `research/materials.md`, `docs/FABRICATION.md` | **A$0** |
| **LOW** | **2. Gear Material & Backlash Sync** | PLA/PETG gears; W4 (`0.15 mm`) vs W5 (`0.31 mm`) backlash mismatch | PETG outlasts PLA on driven pinions; excessive backlash clacks on intermittent gears | Print motor pinions & Train M1/M2 drivers in **PETG**; reconcile backlash via `print/fit_test_kit/` coupon before batch-printing. | `cad/gears/GEARMAP.md`, `PRINTING.md` | **A$0** |

---

## Phase 0 Study-Piece Validation Checklist (Do Before Full-Build Spend)
Before buying the full BOM, validate these 5 physical unknowns on the A$50 Phase 0 bench test:
1. **Servo detach test:** Command 1× Feetech FS90MG via PCA9685 to `pulse_us = 0` — confirm zero buzz and free shaft.
2. **TPU bellows 1,000-cycle test:** Print `A01` upright (dried TPU 95A), cycle 500–1,000×, inspect fold roots + soap-bubble leak test, and measure actual compression force.
3. **mmWave self-trigger test:** Mount LD2450 behind 1 mm plain PLA with rear foil shield next to a spinning test gear + ceiling fan ON; verify `Y_min/Y_max` rejects both.
4. **Silicone 10 g patch test:** Pour 10 g Ecoflex 00-30 onto a scrap of the exact PLA mould spool (soap-washed, no IPA, no shellac) + release agent; verify tack-free cure in 4 h.
5. **Gear fit-test coupon:** Print `print/fit_test_kit/fit_test_gears_m200.stl` in PETG + PLA, smear Super Lube PTFE, spin by hand + motor, and check acoustic noise at 1 m in a quiet room.
