# Iris textures (`assets/iris/`) — DEPRECATED (W26 / R2 P0-1)

**Do NOT use `gen_iris.py` or the procedural PNGs in this folder for the build.**
`REVIEW_R2.md` (P0-1) found that `gen_iris.py` produces geometric crypt artifacts and a hard pie-chart red mask on `iris_crossed.png`, and that home-inkjet procedural prints look like flat stickers under glass.

## Replacement eye pipeline (see `docs/FABRICATION.md` §6)
1. **Dominant `(370, 140)` & Crossed-Out `(110, 470)`:** Real **24 mm acrylic reborn doll eyes** (`MAT-A18`, A$13.20/pair, Aussie Reborn Supplies) adapted into the W7 Ø24 mm gimbal cup.
2. **REV4 `(795, 330)` & Hidden `(440, 330)`** *(plus Trapped only if re-enabled by user)*: **CC0 macro photographs of real human irises** (varied natural colours: washed-out blue-grey for REV4, pale watery grey-blue for Hidden) laid out at exact **Ø10.0 mm** (with Ø9.8/10.2 mm brackets + 50 mm calibration bar) on a 6 × 4" sheet and printed at a commercial photo lab (**Officeworks photo kiosk, A$0.15/sheet**), domed under 10 mm clear glass cabochons (`FAB-3`).

*Legacy `gen_iris.py` and PNGs are kept in-tree for historical reference only.*
