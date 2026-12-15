# HUMAN ON DISPLAY — Orchestrator Project State (updated 2026-12-16 09:40 AEST)

## What this is
Biomechanical-horror kinetic wall artwork, 914x610x~90mm landscape, public repo: github.com/Toom68/humanondisplay
Artistic thesis: a human crammed into a photo frame too small for them — density = compression, the frame CONTAINS
the organism. Full-frame gear/flesh/vessel coverage; nothing floating or decorative — everything meshed, plumbed,
or growing.

## Current state
- MAIN PIECE FULLY ENGINEERED: ~140-position gear field (116 verified meshes), real anatomical NIH-derived organ
  masters + silicone moulds, pneumatics/hydraulics/eyes/structure CAD all validated watertight, A1-Mini sized.
- Compression pass (W29) merged: dive-behind pipe integration, 4mm capillary web, frame-pressure flesh, print mass
  5.7kg -> ~2.8kg (shell moulds, thin sparse plates, hidden tiles deleted).
- Firmware complete + Codex-reviewed + all 4 HIGH/MED bugs fixed (W28); 11 C++ suites green.
- Trachea routing defect FIXED locally (orchestrator): bent clipped hose diving behind CP-3, torn end re-emerges.
- Local render pipeline: ~/tools/blender-4.2.3-linux-x64 with GPU setup script /tmp/gpu_setup.py (GTX1660S CUDA/OPTIX).
  Command: blender -b --python /tmp/gpu_setup.py --python renders/scripts/render_all.py -- --shots <shot|all> --scale 100 --samples 64

## In flight (2026-12-16 morning)
- Full final render batch locally (/tmp/final_render_all.log)
- W30: Study Edition (A$50 A4 version) compression-density finish — branch w30-study-edition
- W31: booklet sync with compression design — branch w31-booklet-sync

## Key facts for any agent
- docs/LAYOUT.md = canonical positions (Y-up). docs/ART_DIRECTION.md = restraint law. PRINTING.md = print truth.
- Cloud workers flaky in morning hours: ALWAYS instruct PUSH EARLY AND OFTEN; wrap launches in retry loops;
  parallel duplicate agents can diverge — check branch ancestry before merging.
- Render-only materials guide: renders/scripts/materials.py; scene assembly build_scene.py; shots render_all.py.
- Export zip lives OUTSIDE git (>100MB); regenerate after final renders.
- 5 pending user decisions in docs/MORNING_BRIEF.md (budget path, organ depth, trapped eye, art confirm, liquid loop).
