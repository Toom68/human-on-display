# HUMAN ON DISPLAY — Art Direction & Restraint Charter (W26 / R2)

**Purpose:** Lock in the artistic credibility directives from `REVIEW_R2.md` so future contributors (CAD, fabrication, rendering, firmware) never regress into Spirit Halloween gore, hobby-robot bezels, gaming-PC watercooling, or cheap steampunk clutter.

---

## 1. Core Philosophy: Quiet Dread Over Theatrical Maximalism

The conceptual core of *Human on Display* is gallery-grade biomechanical horror: a silent, traumatised machine-organism that startle-freezes on approach, breathes unevenly through a mechanical diaphragm, hides an eye that only watches an empty room, and occasionally suffers an internal metronomic takeover against its own erratic heart.

**Three non-negotiable guardrails:**
1. **Subtraction beats addition.** Dread lives in negative space, deep shadow cavities, reluctant movement, and unanswered bureaucratic cruelty — never in explaining the backstory on a bright silver plaque or covering every square centimetre in red paint.
2. **Material truth where the eye lands.** 95% 3D-printed plastic reads as a maker prop even under good paint. Inject **20–30% real metal and real rubber** (bent mild-steel ribcage, sheet-metal cover plates, real steel chain, real rubber O-ring belt, stainless jubilee clips, blackened socket-head screws) so genuine metallic specular reflections anchor the painted PLA gears around them.
3. **Organic and mechanical must fight for territory.** No sticker-book collage of evenly spaced items on a flat board, no floating orphan gears, no exposed 60 × 60 mm 4-bolt square servo faceplates, and no dead-straight glossy pipes neatly bisecting the canvas into an upper shelf and lower basement.

---

## 2. Before / After Directives (Single Reference Table)

| Domain | BEFORE (Prop / Maximalist Drift) | AFTER (Locked Art Direction) | Owning Doc(s) |
|---|---|---|---|
| **Eyes — Optics** | Procedural `gen_iris.py` (wineglass crypt artifacts, pie-chart red mask) on home inkjet under craft glass | **Dominant + Crossed-Out:** real **24 mm acrylic reborn doll eyes** (`MAT-A18`, A$13.20/pair). **REV4 + Hidden:** CC0 **macro human iris photos** printed at commercial photo lab (Officeworks 6×4", A$0.15) under 10 mm glass dome (`FAB-3`). `gen_iris.py` scrapped. | `docs/FABRICATION.md` §6, `assets/iris/README.md` |
| **Eyes — Sockets & Count** | 5 eyes; bare 60 × 60 mm 4-bolt square PLA faceplates; decorative staples glued onto rigid plastic ring; 5-paddle ninja-star occluder | **4 eyes recommended default** (**Trapped eye cut**; firmware keeps code, config disables; user confirms in morning). **Bury every square faceplate** under torn flesh collars, oxidised steel apertures (`CP-3`), or shadow cavities (`CP-2`). Crossed-Out eye gets an **X-stapled fleshy silicone shroud** with real rusted steel staples. REV4 gets an asymmetric industrial shutter wheel. | `docs/FABRICATION.md` §3.2 & §6.3, `docs/LAYOUT.md`, `docs/FIRMWARE.md` |
| **Plaque & Marker Notes** | 155 mm bright silver trophy plaque centred at bottom; 10 video-game marker notes including prison tally marks `|||| \|\|\|`, `"v2?"`, and `[hard line 1]` | **Small tarnished stamped industrial equipment tag (60–80 mm)** reading `STOP TALKING`, oil-dulled, mounted near severed throat `(815–885, 195–220)` or inner frame rebate (discovered, not announced). **Strictly 4 clinical shop marks only:** `V1` (rib strut), `Ø4.0 x2 →` (rib mount), `REV 4` (REV4 aperture), `CLOSED` (throat valve). Tallies, `"v2?"`, and hard lines permanently deleted. | `docs/FABRICATION.md` §8, `docs/LAYOUT.md`, `docs/DESIGN_PROPOSAL.md` |
| **Blood & Fluids** | 14 blood zones (`BL-1..14`) including frame pools & gear-train spatter; student crimson acrylics (fade to pink); water-based acrylic mixed into solvent Tamiya X-27 (curdles) | **Blood cut ~65% to 4–5 surgical focal zones** (`STATIC_01`, `STATIC_02`, Crossed-Out slit, selective torn trachea, heart base splices); fresh wet gloss at 2–3 points only. Rest of board weathered with **dark machine oil (`B4-oil`), dry rust (`B4-rust`), and translucent amber-yellow serous seepage (`B4-serous`)**. Lightfast **PV19 Permanent Alizarin Crimson + PBr7 Burnt Umber**. Darken X-27 **only** with Tamiya **X-19 Smoke / X-1 Black** or alcohol ink. | `docs/FABRICATION.md` §1.8 & §2 |
| **Silicone Organs & Flesh** | Un-smoothed FDM moulds ("lean: skip primer"); crumpled-foil flesh sheets (geometric paper creases); un-powdered wet silicone (lint magnet in Brisbane) | **MANDATORY mould smoothing** on Hero Organs (Heart + Lungs): primer-filler + wet-sand + sealer (passing G1) OR sulfur-free clay-over-core. Flesh patches use **sponge-stipple + pulled fascia strands** (no foil creases). **Anti-dust rule:** matte-powder all non-wet silicone; restrict wet glaze strictly to recessed crevices and surgical focal points. | `docs/FABRICATION.md` §1.2, §1.6 & §4.4 |
| **Real Metal & Rubber** | All-FDM plastic: printed PLA ribs, rigid printed TPU throat belt (`B05`) on rounded tray (`B01`), printed chain, printed PETG thumbscrews | **Bent 6.3 mm mild steel rod** ribcage (keeping W15 pivot/servo CAD); **real black rubber O-ring** throat belt (`B05` deleted; bolt direct to steel plate `CP-3`/board); **real steel jack/roller chain**; **stainless jubilee clips + brass barbs**; **blackened M3/M4 socket-head cap screws**; **2–3 real sheet-metal cover plates (`CP-1..3`)**. | `docs/REAL_MATERIALS.md`, `cad/pneumatics/PNEUMATICS.md` |
| **Composition & Silhouette** | Wood-look paper-foil frame bolted to 20 segmented PLA blocks; floating orphan static gears (`STATIC_03..07`); exposed 273 mm beige bellows box; Pipe Highway bisecting canvas | **Continuous matte-black shadow-box perimeter** (matte-black frame + continuous black aluminium angle/flat bar or black bookcloth hiding all 20 extension seams). **Zero floating orphan gears** (static gears half-buried under `CP-1..3` or crushed in flesh). **Bellows recessed behind cutaway plate `CP-2`**. **Pipe Highway partially swallowed** at 2 crossings (`P-d` flesh + `CP-2` plate), frosted near clamps, dark-tinted return main (or Phase-1 fluid deferral). | `docs/LAYOUT.md`, `docs/layout.json`, `docs/FABRICATION.md` §5 |
| **Behavioural Restraint** | Eager synchronized Haunted-Mansion eye-lock; 32–34 bpm noisy lung panting; identical fixed cascade every trigger | Reluctant, staggered, occasionally refusing eye-lock; **cap TENSE breathing at 16–20 bpm** (shallow, hitched, quiet gasps); variable freeze holds (4–6 s) and occasional non-response so the sensor cannot be solved in 30 seconds. *(W25 tuning target.)* | `docs/FIRMWARE.md`, `REVIEW_R2.md` P3-1 |

---

## 3. Anti-Regression Checklist (Run Before Any CAD, Render, or Finishing Commit)

- [ ] **No square servo faceplates visible** from the front of the board.
- [ ] **No floating orphan gears** unmeshed in empty board space.
- [ ] **No procedural `gen_iris.py` outputs** or home-inkjet iris stickers.
- [ ] **No rigid 3D-printed "flexible" belts** (`B05`), printed ribcage arms, or printed PETG thumbscrews on visible faces.
- [ ] **No blood outside the 4–5 focal zones** — use machine oil, rust, and amber serous seepage everywhere else.
- [ ] **No water-based acrylic in Tamiya X-27** — solvent-compatible X-19/X-1 or alcohol ink only.
- [ ] **No un-smoothed FDM moulds** for the Heart or Lungs, and **no foil-crease flesh sheets**.
- [ ] **No trophy plaque, tally marks, `"v2?"`, or edgy narrative scrawls** — tarnished 60–80 mm equipment tag + 4 clinical marks only.
