# CONSOLIDATED BUDGET ANALYSIS — the honest picture (2026-12-16, pre-CAD quantities)
Consolidated from the four research packs. All AUD. All listings in research/*.md.

## Verified cost floors by subsystem (leanest sensible verified paths)
| subsystem | lean AUD | notes |
|---|---|---|
| Frame + backing board + wall mounting | ~70 | Kmart $20 + store-cut MDF ~$20-25 + cleat/anchors ~$28 |
| Filament (PLA+PETG+TPU ~3kg) | ~87 | eSUN Amazon AU pricing |
| Mechanical hardware lean | ~160-245 | motors, steppers, bearings, shafts, fasteners, lube (ex-filament) |
| Electronics verified core | ~320 | incl 13 servos $88, PSU $46, radar $17, Pico $14, drivers; AliExpress servos saves ~$60 |
| Liquid circulation lean | ~159 | vinyl mains; rigid acrylic pipe highway look adds ~$49-90 |
| Silicone + practical fx lean | ~174 | Ecoflex kit, pigments, blood system, rust, frame stain |
| **FULL-VISION TOTAL** | **~$970-1095** | shipping extra; some salvage possible |

## The gap
User's target envelope was A$200-350 total. **The full vision cannot be built for that.** This is not
padding — it's verified AU retail reality. Even maximal trimming struggles below ~$700 for everything.

## Options for the user (morning decision)
### Option A — PHASED build (recommended, matches original brief intent)
Spread cost over months; each phase is a complete working stage:
- PHASE 0 study piece: ~A$50 (existing budget covers it!) — validates all techniques
- PHASE 1 structure + gear field + eyes + firmware (NO organs/liquid yet): ~$350-420
  — already a creepy, moving, watching artwork on the wall
- PHASE 2 organs (silicone heart/lungs/flesh + finishing): +~$200
- PHASE 3 liquid circulation: +~$160-250
- PHASE 4 final finishing/blood/aging: +~$80
### Option B — trimmed "dark heart" build (~$450-500)
Drop liquid entirely (light-pulse tubes instead, ~$15), latex organs instead of platinum silicone,
AliExpress servos, salvaged motors. Everything else stays.
### Option C — expand budget to ~$900-1000 phased or upfront. Full vision as designed.

## What is NOT recommended
Cutting corners on the PSU (certification/safety), servo count below eye-count minimum, or skipping
Phase 0 validation. False economies: buying cheap silicone that inhibits cure; unrated mains supplies.

## Phase 0 detailed budget (study piece) — fits the original A$50
Kmart A4 frame ~$5 | nano/esp32 micro ~$10 | 2-3 SG90 servos ~$9 | small silicone kit share ~$15 |
blood/rust/paint consumables share ~$8 | motor or salvage ~$3 → ~$50. Details in W17 study-piece design.

## PRINT REALITY UPDATE (W27 regen, post-integration)
Full-build print package: **104 plates, ~427h print time, 5.72kg filament (3 PLA + 4 PETG + 1 TPU spools ~A$230)**.
This is 3-4 weeks of continuous printing — but phased building means you never print it all at once:
print per phase, assemble per phase. Biggest drivers: organ mould blocks (chunky), 48 layer-plate tiles.
FUTURE OPTIMIZATION (not done): hollow/slim mould shells, reduced tile coverage where machinery crowds out
plates anyway, could plausibly cut 30-40%. Filament cost already included in the ~A$970-1100 estimate.
