You are W30 — the STUDY EDITION finisher for HUMAN ON DISPLAY (biomechanical horror kinetic wall art).
Repo: github.com/Toom68/humanondisplay — branch: w30-study-edition. PUSH EARLY AND OFTEN (commit+push after every
meaningful step — cloud sessions can die without warning). If a push fails, retry until it succeeds.

CONTEXT: The main 914x610mm piece is finished (compression density pass merged: full-frame gear coverage,
"victim crammed into a frame too small" density thesis, integrated circulation, lightweighted prints).
The A4 study piece (study-piece/, A$53.54 Tier-1 verified shopping list, OpenSCAD CAD in study-piece/cad/,
firmware in study-piece/firmware/) predates that art direction and reads sparse. The user is budget-constrained
and will likely BUILD this edition first — it must be a complete small artwork, not a test rig.

READ FIRST: docs/ART_DIRECTION.md, docs/DECISIONS.md (compression thesis entry), docs/REAL_MATERIALS.md,
study-piece/STUDY-PIECE.md, study-piece/cad/*.scad. Also look at docs/LAYOUT.md compression zones for the big piece.

TASKS:
1. COMPRESSION DENSITY PASS on the A4 layout (study-piece/cad/): extend the gear field from 7 gears to 14-18
   positions — driven branch keeps existing meshing math (BOSL2 gear_dist), add static fossil gears + idlers
   MESHING INTO train edges reaching toward all four frame edges (nothing floating/decorative — everything
   meshed, plumbed or growing). At least 2 flesh-packed jammed fossils. Add frame-pressure flesh spill in
   bottom-left corner and compress the eye's flesh surround against the right frame edge. Update carrier
   plate / add small carrier islands as needed — all parts MUST fit A1 Mini 180x180 bed. Validate every new
   STL watertight + meshing center distances (script exists in study-piece/cad or cad/gears — reuse).
2. VESSEL INTEGRATION: add thin vessel tubing routing to the layout (physical: red silicone tube or painted
   acetoxy strands — consumables already in Tier 2) connecting lung membrane -> gear field -> eye region ->
   frame edges, clipped with tiny printed clips (design 1 clip STL). Document in the assembly steps.
3. UPDATE study-piece/STUDY-PIECE.md: reframe as "HUMAN ON DISPLAY — STUDY EDITION (A4)", a complete artwork
   that also validates techniques for the big build. Update composition diagram (ASCII), print budget table
   (filament grams + hours), and assembly sequence. COST DISCIPLINE: added gears/clips are filament-only —
   Tier-1 shopping total must stay <= A$55. Note honestly what the edition does NOT have vs the big piece
   (no liquid loop, no radar tracking — eye sweeps/searches on Pico firmware patterns instead).
4. RENDER (optional but valued): if blender+scripts available in renders/scripts, attempt one small scene
   or OpenSCAD PNG previews of the new gear layout; otherwise commit layout SVG/PNG from the scad tooling.
5. VERIFY: all new STLs manifold (use the repo's validation scripts), plates fit 180mm bed, meshing distances
   mathematically correct. Paste verification output in commit message or PRINTING notes.

RULES: follow existing repo conventions; do not break existing validated STLs; commit messages concise;
final message must summarize: gear count, validation results, filament/time estimate, doc sections updated.
