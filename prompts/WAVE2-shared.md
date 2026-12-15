
---

## FILE DELIVERY PROTOCOL (all wave-2+ workers)
- Work in ~/work/ (create it). Put ALL deliverable files there in a clean folder structure.
- Test whether you can push to GitHub: `git ls-remote https://github.com/Toom68/human-on-display.git` and
  `gh auth status`. If you CAN push: clone the repo, put files in the right folders, push a branch named
  after your worker id (e.g. w5-gears). If you CANNOT: just leave files in ~/work and report absolute paths —
  the orchestrator will scp them back.
- VALIDATION IS MANDATORY: every STL/3MF must be verified watertight/manifold (use trimesh or admesh or
  OpenSCAD errors). Report validation results. An unvalidated file is a failed deliverable.
- All parts must fit a 180x180x180mm Bambu A1 Mini print volume. Split bigger parts with proper joints
  (dowels/dovetail/puzzle connectors + bolt holes), never just "cut in half".
- End your turn with: (1) completion summary, (2) full list of file paths produced, (3) validation results,
  (4) anything unfinished or needing physical print testing. Be brutally honest — untested is untested.
