# ENGINEERING DECISION LOG — locked unless noted
Updated continuously by the Orchestrator as research lands.

## From W4 mechanical research (2026-12-16)
- CAD toolchain: OpenSCAD (dev snapshot, Manifold backend) + BOSL2 gears.scad for gear generation.
- Gear topology: NOT one serial 60-gear chain (friction stalls it). 3 parallel branched sub-trains,
  max 5-8 mesh hops per motor, ~12-15 driven gears/motor + 15-20 static flesh-jammed gears.
- Gears: module 1.5-2.0 herringbone for runners, 0.15mm backlash allowance, PTFE synthetic grease.
- Centre distances locked by PRINTED bearing-carrier plates (A1 Mini XY precision), not hand-drilled board.
- Motors: 3-4x 28BYJ-48 5V steppers (quiet, cheap, long-life) for gear trains + heart escapement;
  1x 12V 37mm gearmotor under-volted for lung crank (higher torque).
- Budget reality: full retail mechanical BOM A$438 over envelope; lean path A$195-245. USE LEAN PATH.

## From W3 materials research (2026-12-16)
- Lean materials+fx total ~A$174 (ex-shipping). Eyes: print iris photo + 25mm glass cabochon dome
  (cheap, hyperrealistic) rather than buying prosthetics. Verify compatibility with W7 eyeball geometry (24mm).
- Permanent blood: dual-surface system (see report) — kitchen syrup recipes fail permanently (mould/bugs).
- Rust: real chemical rust on zinc-stripped staples (~$13); rust-effect paint for printed brackets.
- Frame: gel stain evidence on foil-wrap is mixed — test first; fallback matte black.
- Silicone: products/shore per organ in report; silicone-on-silicone bonding required for paint durability.

## Pending: W1 electronics, W2 fluids (running)
## Cross-worker coordination notes
- W5 gears must follow the 3-sub-train topology + module/backlash decisions above (was launched pre-research
  with correct-but-generic guidance; review at integration, adjust if conflicting).
- W7 eye modules: eyeball shell must fit 25mm cabochon iris dome process from W3.
