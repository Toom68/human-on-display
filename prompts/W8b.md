
---

# YOUR ASSIGNMENT: ORGAN MASTERS + MOULDS (worker W8b — RELAUNCH)
A previous worker completed this scope but its VM died before pushing. You must recreate it — and this time
PUSH EARLY AND OFTEN: create branch w8b-organs and push within your first 20 minutes with whatever exists,
then push after every major file. If git push fails, diagnose immediately (proxy/DNS) and report in your
final message exactly what state the push is in.

## Scope
Source and adapt REAL anatomical models into manufacturable organ masters for silicone casting:
1. HEART: use NIH 3D Print Exchange heart model 3DPX-022787 (CC0) or equivalent CC0/CC-BY anatomical heart.
   Scale to ~130mm tall. HALF-RELIEF: it mounts flat-backed to the board, protruding ~40mm max.
   Flatten the back, add a flange lip for mould clamping. Include 4 shallow rib-groove guides on the surface
   where the ribcage ribs will pass over it (export groove centrelines as JSON). Two versions: solid master,
   and hollow-skin (6mm wall) variant. NO undercuts in mould pull direction.
2. LUNGS: NIH 3DPX-023883 (CC BY 4.0 — attribution required, document the credit line) or equivalent.
   Right lung 150mm, left lung 110mm, half-relief, real lobes/pleura texture, bronchus/artery/vein stubs.
   CRITICAL VARIANTS: hollow thin-walled (2.5mm and 3.0mm wall) inflatable versions — they inflate forward
   with air from the pneumatic system (max ~15mm inflation). Backing plate with air barb + M3 nut traps
   and collar so inflation can only go forward. Cap all hollow stub ends airtight.
3. FLESH PATCHES F1-F4: procedural membrane/fat sculpts (no source models exist): membrane sagging between
   anchor points, holes, fat lumps, thin edges ~0.6mm. 5-11 cm3 silicone each. 2-part press moulds.
   F1 web (membrane with holes), F2 gearcap (drapes over a gear), F3 fatpad, F4 drape.
4. MOULDS for heart + lungs + flesh: cavity block + swappable lids (solid lid / core lid for hollow casts),
   cone registration keys, M4 clamp bolts, 7mm sprue, vents at air-trap points. Lung-R mould split into
   printable sections (must fit A1 Mini 180mm!) with dowels+bolted ears. ALL mould parts print without supports.
5. ORGANS.md: sources+licenses, casting process (reference docs/FABRICATION.md), Shore/pigment targets,
   positioning per docs/LAYOUT.md (heart center (190,240) y-down; lungBIG (710,440); lungSMALL (400,470)).
6. Validate every STL watertight/volume/A1-mini-fit. Renders: turntables or multi-views of masters+moulds.

Clone the repo https://github.com/Toom68/human-on-display first — read docs/LAYOUT.md, docs/DECISIONS.md,
cad/pneumatics/PNEUMATICS.md (lung air interface!), docs/FABRICATION.md silicone section before designing.
Deliver under cad/organs/ on branch w8b-organs.
