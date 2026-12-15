# SHARED PROJECT CONTEXT — HUMAN ON DISPLAY (abbreviated for regen task)
You are a worker on the HUMAN ON DISPLAY biomechanical art project. Repo: https://github.com/Toom68/human-on-display
Builder: beginner, Brisbane AU, Bambu Lab A1 Mini (180x180x180mm FDM). Everything must fit that printer.

---

# YOUR ASSIGNMENT: PRINT PACKAGE REGENERATION (worker W27)
The print package in print/ was generated BEFORE the integration fix wave (W23/W24 moved/replaced many parts)
and BEFORE cad/organs/ + cad/ribcage/ existed. Regenerate it against current main. Branch w27-print-regen.

1. Run/extend print/scripts/print_pipeline.py to re-inventory ALL STLs on main (now includes organs, ribcage,
   pulse chambers, slip clutches, new structure parts). Note deletions: rigid throat belt B05 (real rubber
   O-ring now), printed rib STL elements replaced by bent steel rod (check docs/REAL_MATERIALS.md and
   docs/ART_DIRECTION.md for what is no longer printed) — EXCLUDE non-printed items and document exclusions.
2. Regenerate print/INVENTORY.md + inventory.csv + PLATES.md + plate .3mf/.svg/.json for all current STLs,
   materials per original assignments (PLA/PETG/TPU). Validate every plate fits 180mm + parts watertight.
3. Update totals: print time, filament grams, spool counts.
4. Update PRINTING.md print-order advice if organ moulds change priorities (moulds are large — schedule smart).
5. Verify booklet appendix consistency: if print plate count changed significantly, note it in
   print/REGEN_NOTES.md for the orchestrator (booklet already written — do not edit booklet/).
End report: before/after totals, validation results, exclusions list.
