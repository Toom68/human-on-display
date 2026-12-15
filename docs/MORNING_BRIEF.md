# MORNING BRIEF — HUMAN ON DISPLAY overnight build (2026-12-16)
*Written for the user, who approved composition D5 and authorized full overnight engineering.*

## TL;DR
[fill at end]

## WHAT EXISTS NOW (verified, in repo)
| package | status | where | honest validation level |
|---|---|---|---|
| Composition D5 | approved | concepts/sketches/D5_final.png | schematic approval only |
| Research x4 | done | research/*.md | real AU listings, prices dated |
| Gear system CAD | done | cad/gears/ | digitally validated meshes+STLs, NOT printed |
| Structure CAD | done | cad/structure/ | digitally validated, NOT printed |
| Eye mechanisms CAD | done | cad/eyes/ | digitally validated, NOT printed |
| Lung+throat pneumatics | done | cad/pneumatics/ | digitally validated, NOT printed |
| Hydraulics hardware | done | cad/hydraulics/ | digitally validated, NOT printed |
| Firmware + simulator | done | firmware/, simulator/ | C++ tests pass, sim demo renders; NOT compiled for ESP32 yet |
| Fabrication manual | [pending] | docs/FABRICATION.md | |
| Organs masters | [pending] | cad/organs/ | |
| Ribcage mech | [pending] | | |
| Print package | [pending] | | |
| Study piece | [pending] | | |
| Beauty renders | [pending] | renders/ | |
| Assembly booklet | [pending] | | |
| Iris textures | done | assets/iris/ | procedural v2 |

## THE BUDGET TRUTH (read first — decision needed)
Full vision verified cost ~A$970-1100, not the A$200-350 envelope. See docs/BUDGET.md.
Options: A) phased build over months (recommended — phase 1 alone is a complete creepy artwork);
B) trimmed ~$450 dark-heart version (no liquid); C) expand budget. Phase 0 study piece fits the
original A$50 regardless.

## KEY DEVIATIONS YOU SHOULD KNOW
1. Eyes are 5 total (4 visible + 1 hidden) — you said 3-4 early; design drifted. Easy to cut one.
2. Radar switched to HLK-LD2450 + ESP32 (firmware exists for it; research's Rd-03D/Pico is alternative).
3. Nothing is physically printed/validated — everything is CAD + math + digital validation.
   Phase 0 exists exactly to de-risk cheaply.
4. [more during integration]

## WHAT TO REVIEW FIRST (in order)
1. renders/ beauty images — does it LOOK right?
2. docs/BUDGET.md decision
3. simulator demo — does the BEHAVIOUR feel right?
4. [integration blockers list]

## OVERNIGHT METRICS
[workers run, cost estimate, commits]
