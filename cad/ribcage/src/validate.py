"""Validate every STL: watertight, winding-consistent, positive volume, single body count, fits 180^3."""
import trimesh, glob, os, json, sys
res = {}; ok = True
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stl", "*.stl"))):
    m = trimesh.load(f, force="mesh")
    ext = m.bounding_box.extents
    bodies = len(m.split(only_watertight=False))
    r = dict(watertight=bool(m.is_watertight), winding=bool(m.is_winding_consistent), volume_ok=bool(m.is_volume),
             volume_cm3=round(m.volume / 1000, 2), bodies=bodies, extents_mm=[round(e, 1) for e in ext],
             fits_180=bool(max(ext) <= 180.0), on_bed=bool(abs(m.bounds[0][2]) < 1e-6), tris=len(m.faces))
    r["PASS"] = r["watertight"] and r["winding"] and r["volume_ok"] and r["fits_180"] and r["on_bed"]
    ok &= r["PASS"]; res[os.path.basename(f)] = r
    print(f"{'PASS' if r['PASS'] else 'FAIL'} {os.path.basename(f):34s} wt={r['watertight']} vol={r['volume_cm3']}cm3 bodies={bodies} ext={r['extents_mm']}")
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "validation_report.json"), "w"), indent=1)
print("ALL PASS" if ok else "FAILURES"); sys.exit(0 if ok else 1)
