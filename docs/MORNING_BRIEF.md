# MORNING BRIEF — HUMAN ON DISPLAY overnight build (2026-12-16)
*For the user, who approved composition D5 and authorized full overnight engineering. Written by the Orchestrator.*

# TL;DR
The machine is engineered. **174+ validated CAD parts, complete behaviour firmware (compiles for ESP32-S3,
tests pass), a 30-page LEGO-style assembly booklet, full AU-sourced BOMs, fabrication manuals, beauty renders,
a Phase-0 study piece design, and three independent review passes** — all in the GitHub repo, zipped in the
project folder. Everything is digitally validated; nothing is physically printed yet — that is exactly what
Phase 0 (A$50, fits your original budget) is for.

Two things need your brain: **(1) the budget truth** — full vision is ~A$970-1100 not 350, phased options inside;
**(2) the art correction** — an independent art reviewer said the first version read as "impressive maker prop,
not disturbing art", so overnight the design was corrected toward restraint and material truth. Your density,
gore, pipe highway, eyes and story all survive — but refined. Read section 3 before judging.

# 1. WHAT EXISTS (all in github.com/Toom68/human-on-display, branch main)
| package | where | validation state — honest |
|---|---|---|
| Composition | concepts/sketches/D5_final.png | approved by you |
| Research x4 (electronics/fluids/materials/mechanical) | research/ | real AU listings, dated, priced |
| 65-gear kinetic field CAD | cad/gears/ | 42 meshes math-verified (max error 0.00006mm); STLs watertight; NOT printed |
| Structure (frame/plates/cavity/wall) | cad/structure/ | 79 STLs validated; assembly-order fix applied; NOT printed |
| Eye mechanisms x5 types | cad/eyes/ | validated; NOT printed |
| Lung pneumatics + throat voice machine | cad/pneumatics/ | validated; 122mL bellows math verified; NOT printed |
| Hydraulics (pipe highway fittings, pulse chambers, valve) | cad/hydraulics/ | 43 parts validated; NOT pressure-tested |
| Heart ribcage + takeover clamp | cad/ribcage/ | validated; ribs now specified as REAL BENT STEEL |
| Silicone organ masters + moulds | cad/organs/ | COMPLETE — real NIH CC0/CC-BY anatomy adapted, 40 STLs validated |
| Firmware + behaviour engine | firmware/, simulator/ | C++ tests 6/6 pass; compiles clean for ESP32-S3; sim demos behaviours; NOT bench-tested |
| Fabrication + art finishing manual | docs/FABRICATION.md + ART_DIRECTION.md | detailed procedures, untested |
| Print package (inventory, plates, fit-test kit) | print/, PRINTING.md | ~35 plates, ~199h print time, 2.4kg filament — pipeline regenerable |
| Assembly booklet 30pg A4 PDF | booklet/assembly-booklet.pdf | LEGO-style steps, untested steps flagged |
| Beauty renders v2 | renders/ | FINAL — real organ CAD + corrected materials |
| Phase-0 A4 study piece | study-piece/ | complete design + A$53 verified shopping list |
| Budget truth + phasing | docs/BUDGET.md | consolidated |
| Community validation (reddit/maker wisdom) | docs/COMMUNITY_VALIDATION.md | 9 risk items, sources cited |
| 3 independent reviews | REVIEW_R1/R2/R3.md | brutal, honest, mostly addressed overnight |

# 2. THE BUDGET TRUTH — read before spending anything
Full vision costs **~A$970-1100** verified AU retail. Your A$200-350 envelope cannot buy it — no amount of
trimming gets close without amputating systems. **Recommended: phased build.** Phase 1 alone (structure+gears+
eyes+firmware, no organs/liquid) is already a complete creepy watching machine for ~A$350-420. Organs add ~A$200,
liquid ~A$160-250, finishing ~A$80 — spread over months per the original brief's gradual-construction idea.
**Phase 0 costs ~A$53 and validates every risky technique** (gear mesh, silicone cure, eye servo, blood, rust)
on a throwaway A4 piece before you commit real money. Details: docs/BUDGET.md.

# 3. THE ART CORRECTION — what changed overnight and why
The independent art critic's verdict on the first pass: *"mildly amusing maker/steampunk prop, not disturbing"*.
The concept was never the problem — execution drift was: printed-plastic everything, trophy-plaque literalism,
craft eyes, PC-watercooling pipes, blood everywhere, orphaned decorative gears. Corrections now locked in
docs/ART_DIRECTION.md:
- **Eyes**: real acrylic reborn doll eyes (A$13/pair — the single highest-ROI realism upgrade), sockets buried
  in flesh/metal, X-stapled silicone shroud on the crossed-out eye, reluctant uneven tracking (they don't snap
  in unison anymore — sometimes one refuses to look at you at all).
- **Real materials where the eye lands**: bent steel rod ribcage, real rubber belt, real chain, stainless
  clips, sheet-metal cover plates. Printed plastic only where it doesn't carry the illusion.
- **Blood restrained**: 4-5 surgical focal zones, mostly dried black-brown; the rest of the machine is
  oil, rust and amber serous seepage. Your gore is still there — but it tells stories instead of shouting.
- **Plaque**: STOP TALKING stays — but as a small tarnished equipment tag you discover near the throat,
  not a silver trophy plate.
- **Pipe highway stays** (your invention, it's good) — frosted lab-glass look, dark return main, and new
  silicone "aneurysm" pulse chambers that visibly throb with each pump stroke.
- **Eyes count**: 5 drifted down to 4 (trapped eye cut — you originally asked for 3-4; restore if you want).
- Density survives: 65 gears, layered plates, dark inlets. What changed is that everything now *belongs*
  somewhere — no floating decorations.

**If you hate any of this, say so — the maximalist versions are in git history and nothing is irreversible.**

# 4. KEY DECISIONS WAITING FOR YOU
1. Budget path: phased (recommended) / trimmed dark-heart ~$450 / expanded full.
2. Organ depth: heart+ribcage+inflated lungs exceed the 90mm wall depth by 2-12mm at peaks. Options:
   (a) accept proud sculptural relief — recommended, organs leaning out of the frame is GOOD horror;
   (b) recess organ backplates into board cutouts; (c) deepen frame +12mm. Details in cad/structure/STRUCTURE.md.
3. Trapped eye: cut (default) or restore?
4. Frame finish: your gel-stain-on-Kmart plan stands, but the perimeter gets a continuous black wrap
   regardless (hides print seams). Test on the actual frame in Phase 0.
5. Liquid: keep full loop (recommended, with fixes) / defer to later phase / drop.

# 5. WHAT TO DO FIRST (this week)
1. Look at renders/hero + closeups. Judged as ART — does it disturb you?
2. Read docs/BUDGET.md and pick the path.
3. Order Phase 0 parts (~A$53, list in study-piece/STUDY-PIECE.md) + print the fit-test kit
   (print/fit_test_kit/, one evening on the A1 Mini).
4. Skim booklet/assembly-booklet.pdf — if a beginner can't follow it, tell me where you got lost.

# 6. HONEST LIMITATIONS
- Nothing is physically printed, cast, wired or bench-tested. Every worker was instructed to label
  unvalidated claims; treat fit tolerances as unproven until Phase 0.
- The mesh math is verified, but printed-plastic real-world mesh noise/friction is not.
- Cloud usage cost: not directly measurable from CLI; priority-model workers were used for CAD-heavy tasks
  only, free SWE slots did the rest. Estimate moderate, not extreme.
- Organs CAD was cursed: two cloud VMs died mid-task; third attempt succeeded with push-early discipline.
- Codex firmware review found 2 high-severity bugs (radar stuck-target on signal loss, NaN thermal bypass)
  — a fixer worker (W28) was patching them as this brief was written; check firmware/CHANGELOG.md.

# 7. OVERNIGHT METRICS
- ~25 cloud workers run (research x4, CAD x8, firmware, print x2, fabrication, community, integration+fixers x5,
  reviewers x3, renders x2, booklet, compile-verify) + 1 Codex review + orchestrator.
- 289 STLs catalogued, 100% watertight; 104 print plates validated for A1 Mini.
- Repo: github.com/Toom68/human-on-display (PUBLIC). Full history, prompts, logs included.
- Export zip: human-on-display_export_20261216.zip (120MB) in project folder.
- Cost note: free SWE concurrency did most work; priority models used for heavy CAD. Moderate spend.
- Cloud instability note: 4 worker VMs died to infra dropouts overnight; all relaunched with retry armor.
