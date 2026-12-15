#!/usr/bin/env python3
"""
Validate every STL and 3MF in /home/ubuntu/work/structure/ for:
  - Watertight / manifold (trimesh + admesh)
  - Positive volume & consistent winding
  - Zero degenerate/broken edges (admesh)
  - Bambu Lab A1 Mini print volume (<= 180 x 180 x 180 mm)
Also generates ready-to-slice 3MF print-plate bundles for Bambu Studio and validates them.
"""
import glob
import json
import os
import re
import subprocess
import sys
import numpy as np
import trimesh

BASE = "/home/ubuntu/work/structure"
A1_MAX = 180.0

def run_admesh(stl_path):
    res = subprocess.run(["admesh", stl_path], capture_output=True, text=True, check=True)
    out = res.stdout
    def extract_int(pattern):
        m = re.search(pattern, out)
        return int(m.group(1)) if m else -1
    return {
        "degenerate_facets": extract_int(r"Degenerate facets\s*:\s*(\d+)"),
        "edges_fixed": extract_int(r"Edges fixed\s*:\s*(\d+)"),
        "facets_removed": extract_int(r"Facets removed\s*:\s*(\d+)"),
        "facets_added": extract_int(r"Facets added\s*:\s*(\d+)"),
        "facets_reversed": extract_int(r"Facets reversed\s*:\s*(\d+)"),
        "backwards_edges": extract_int(r"Backwards edges\s*:\s*(\d+)"),
        "normals_fixed": extract_int(r"Normals fixed\s*:\s*(\d+)"),
        "parts": extract_int(r"Number of parts\s*:\s*(\d+)"),
    }

def validate_stl(stl_path):
    mesh = trimesh.load(stl_path, force="mesh")
    extents = [round(float(x), 2) for x in mesh.extents]
    fits_a1 = all(x <= A1_MAX + 1e-3 for x in extents)
    ad = run_admesh(stl_path)
    # Check Euler / watertight / volume
    watertight = bool(mesh.is_watertight)
    winding = bool(mesh.is_winding_consistent)
    vol = round(float(mesh.volume), 2)
    ad_clean = (
        ad["degenerate_facets"] == 0
        and ad["edges_fixed"] == 0
        and ad["facets_removed"] == 0
        and ad["facets_added"] == 0
        and ad["backwards_edges"] == 0
    )
    ok = watertight and winding and vol > 0 and fits_a1 and ad_clean
    return {
        "file": os.path.relpath(stl_path, BASE),
        "faces": int(len(mesh.faces)),
        "extents_mm": extents,
        "fits_a1_mini": fits_a1,
        "watertight": watertight,
        "winding_ok": winding,
        "volume_cm3": round(vol / 1000.0, 2),
        "admesh_clean": ad_clean,
        "admesh": ad,
        "PASS": ok,
    }

def place_on_bed(mesh, x, y):
    m = mesh.copy()
    # Shift min X, Y, Z to (x, y, 0)
    bmin = m.bounds[0]
    m.apply_translation([x - bmin[0], y - bmin[1], -bmin[2]])
    return m

def build_3mf_bundles():
    bundles = []

    # 1. Standoffs & Splice Keys Kit (fits easily on 180x180 bed)
    s10 = trimesh.load(f"{BASE}/02_layer_plates/standoff_10mm.stl", force="mesh")
    s20 = trimesh.load(f"{BASE}/02_layer_plates/standoff_20mm.stl", force="mesh")
    s30 = trimesh.load(f"{BASE}/02_layer_plates/standoff_30mm_cavity.stl", force="mesh")
    key = trimesh.load(f"{BASE}/02_layer_plates/plate_splice_key.stl", force="mesh")
    sc = trimesh.Scene()
    for i in range(4):
        sc.add_geometry(place_on_bed(s10, 5 + i*22, 5), node_name=f"standoff_10mm_{i+1}")
        sc.add_geometry(place_on_bed(s20, 5 + i*22, 30), node_name=f"standoff_20mm_{i+1}")
        sc.add_geometry(place_on_bed(s30, 5 + i*25, 55), node_name=f"standoff_30mm_{i+1}")
    for i in range(4):
        sc.add_geometry(place_on_bed(key, 5 + i*40, 85), node_name=f"splice_key_{i+1}")
    p1 = f"{BASE}/02_layer_plates/standoffs_and_keys_kit.3mf"
    sc.export(p1, file_type="3mf")
    bundles.append(p1)

    # 2. Wall Mounting Kit (1 wall cleat + 1 piece cleat + 1 safety tether + 2 spacer pads)
    cw = trimesh.load(f"{BASE}/04_wall_mounting/french_cleat_wall_section.stl", force="mesh")
    cp = trimesh.load(f"{BASE}/04_wall_mounting/french_cleat_piece_section.stl", force="mesh")
    st = trimesh.load(f"{BASE}/04_wall_mounting/safety_tether_anchor.stl", force="mesh")
    sp = trimesh.load(f"{BASE}/04_wall_mounting/wall_spacer_pad.stl", force="mesh")
    sc2 = trimesh.Scene()
    sc2.add_geometry(place_on_bed(cw, 5, 5), node_name="cleat_wall_sec")
    sc2.add_geometry(place_on_bed(cp, 5, 25), node_name="cleat_piece_sec")
    sc2.add_geometry(place_on_bed(st, 5, 50), node_name="safety_tether")
    sc2.add_geometry(place_on_bed(sp, 70, 50), node_name="spacer_pad_1")
    sc2.add_geometry(place_on_bed(sp, 110, 50), node_name="spacer_pad_2")
    p2 = f"{BASE}/04_wall_mounting/wall_mounting_kit.3mf"
    sc2.export(p2, file_type="3mf")
    bundles.append(p2)

    # 3. Frame Adapter Kit (2 corner clips + 4 straight clips + 1 shim pack)
    ac = trimesh.load(f"{BASE}/05_frame_adapter/frame_adapter_clip_corner.stl", force="mesh")
    as_ = trimesh.load(f"{BASE}/05_frame_adapter/frame_adapter_clip_straight.stl", force="mesh")
    sh = trimesh.load(f"{BASE}/05_frame_adapter/frame_spacer_shim_pack.stl", force="mesh")
    sc3 = trimesh.Scene()
    sc3.add_geometry(place_on_bed(ac, 5, 5), node_name="corner_clip_1")
    sc3.add_geometry(place_on_bed(ac, 75, 5), node_name="corner_clip_2")
    for i in range(4):
        sc3.add_geometry(place_on_bed(as_, 5 + i*43, 75), node_name=f"straight_clip_{i+1}")
    sc3.add_geometry(place_on_bed(sh, 5, 112), node_name="shim_pack")
    p3 = f"{BASE}/05_frame_adapter/frame_adapter_kit.3mf"
    sc3.export(p3, file_type="3mf")
    bundles.append(p3)

    # 4. Frame Extension Starter Plate (1 corner + 1 horiz + 2 retainers)
    fc = trimesh.load(f"{BASE}/01_frame_extension/frame_corner.stl", force="mesh")
    fh = trimesh.load(f"{BASE}/01_frame_extension/frame_horiz.stl", force="mesh")
    fr = trimesh.load(f"{BASE}/01_frame_extension/frame_retainer.stl", force="mesh")
    sc4 = trimesh.Scene()
    sc4.add_geometry(place_on_bed(fh, 5, 5), node_name="frame_horiz")
    sc4.add_geometry(place_on_bed(fc, 5, 32), node_name="frame_corner")
    sc4.add_geometry(place_on_bed(fr, 105, 40), node_name="retainer_1")
    sc4.add_geometry(place_on_bed(fr, 138, 40), node_name="retainer_2")
    p4 = f"{BASE}/01_frame_extension/frame_extension_starter_plate.3mf"
    sc4.export(p4, file_type="3mf")
    bundles.append(p4)

    return bundles

def validate_3mf(path):
    scene = trimesh.load(path)
    if isinstance(scene, trimesh.Trimesh):
        meshes = [scene]
    else:
        meshes = list(scene.geometry.values())
    extents = [round(float(x), 2) for x in scene.extents]
    fits_a1 = all(x <= A1_MAX + 1e-3 for x in extents)
    all_wt = all(bool(m.is_watertight) and bool(m.is_winding_consistent) and float(m.volume) > 0 for m in meshes)
    return {
        "file": os.path.relpath(path, BASE),
        "submeshes": len(meshes),
        "extents_mm": extents,
        "fits_a1_mini": fits_a1,
        "all_watertight": all_wt,
        "PASS": fits_a1 and all_wt,
    }

def main():
    stls = sorted(glob.glob(f"{BASE}/**/*.stl", recursive=True))
    stl_results = [validate_stl(p) for p in stls]

    bundles = build_3mf_bundles()
    mf_results = [validate_3mf(p) for p in bundles]

    all_pass = all(r["PASS"] for r in stl_results) and all(r["PASS"] for r in mf_results)

    report = {
        "total_stls": len(stl_results),
        "stls_passed": sum(1 for r in stl_results if r["PASS"]),
        "total_3mfs": len(mf_results),
        "3mfs_passed": sum(1 for r in mf_results if r["PASS"]),
        "all_passed": all_pass,
        "stls": stl_results,
        "3mfs": mf_results,
    }
    with open(f"{BASE}/validation_report.json", "w") as f:
        json.dump(report, f, indent=2)

    # Print summary table
    print(f"\n=== STL VALIDATION ({report['stls_passed']}/{report['total_stls']} PASS) ===")
    for r in stl_results:
        status = "PASS" if r["PASS"] else "FAIL"
        print(f"[{status}] {r['file']:52s} | {r['extents_mm'][0]:6.1f}x{r['extents_mm'][1]:5.1f}x{r['extents_mm'][2]:5.1f} mm | vol={r['volume_cm3']:6.2f} cm3 | wt={r['watertight']} | admesh={r['admesh_clean']}")

    print(f"\n=== 3MF BUNDLE VALIDATION ({report['3mfs_passed']}/{report['total_3mfs']} PASS) ===")
    for r in mf_results:
        status = "PASS" if r["PASS"] else "FAIL"
        print(f"[{status}] {r['file']:52s} | {r['extents_mm'][0]:6.1f}x{r['extents_mm'][1]:5.1f}x{r['extents_mm'][2]:5.1f} mm | parts={r['submeshes']} | wt={r['all_watertight']}")

    if not all_pass:
        sys.exit(1)

if __name__ == "__main__":
    main()
