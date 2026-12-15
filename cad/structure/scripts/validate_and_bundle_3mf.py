#!/usr/bin/env python3
"""
W24 Structural Validator & 3MF Bundler
Validates every STL and 3MF in cad/structure/ for:
  - Watertight / manifold (trimesh)
  - Positive volume & consistent winding
  - Bambu Lab A1 Mini print volume (<= 180 x 180 x 180 mm)
Also generates ready-to-slice 3MF print-plate bundles for Bambu Studio and validates them.
"""
import glob
import json
import os
import sys
import trimesh

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
A1_MAX = 180.0


def validate_stl(stl_path):
    mesh = trimesh.load(stl_path, force="mesh")
    extents = [round(float(x), 2) for x in mesh.extents]
    fits_a1 = all(x <= A1_MAX + 1e-3 for x in extents)
    watertight = bool(mesh.is_watertight)
    winding = bool(mesh.is_winding_consistent)
    vol = round(float(mesh.volume), 2)
    ok = watertight and winding and vol > 0 and fits_a1
    return {
        "file": os.path.relpath(stl_path, BASE),
        "faces": int(len(mesh.faces)),
        "extents_mm": extents,
        "fits_a1_mini": fits_a1,
        "watertight": watertight,
        "winding_ok": winding,
        "volume_cm3": round(vol / 1000.0, 2),
        "PASS": ok,
    }


def place_on_bed(mesh, x, y):
    m = mesh.copy()
    bmin = m.bounds[0]
    m.apply_translation([x - bmin[0], y - bmin[1], -bmin[2]])
    return m


def build_3mf_bundles():
    bundles = []

    # 1. Bearing Carriers & Standoffs Kit (02_layer_plates)
    b_s = trimesh.load(f"{BASE}/02_layer_plates/bearing_carrier_608zz_single.stl", force="mesh")
    b_t = trimesh.load(f"{BASE}/02_layer_plates/bearing_carrier_608zz_twin_32mm.stl", force="mesh")
    b_m4 = trimesh.load(f"{BASE}/02_layer_plates/bearing_carrier_m4_624zz_single.stl", force="mesh")
    b_mp = trimesh.load(f"{BASE}/02_layer_plates/bearing_carrier_motor_pinion_608zz.stl", force="mesh")
    sp = trimesh.load(f"{BASE}/02_layer_plates/plate_standoff_spacer_pack.stl", force="mesh")
    sc1 = trimesh.Scene()
    sc1.add_geometry(place_on_bed(b_t, 5, 5), node_name="carrier_608zz_twin_1")
    sc1.add_geometry(place_on_bed(b_t, 90, 5), node_name="carrier_608zz_twin_2")
    sc1.add_geometry(place_on_bed(b_s, 5, 40), node_name="carrier_608zz_single_1")
    sc1.add_geometry(place_on_bed(b_s, 58, 40), node_name="carrier_608zz_single_2")
    sc1.add_geometry(place_on_bed(b_mp, 112, 40), node_name="carrier_motor_pinion")
    for i in range(4):
        sc1.add_geometry(place_on_bed(b_m4, 5 + i * 40, 92), node_name=f"carrier_m4_{i+1}")
    sc1.add_geometry(place_on_bed(sp, 5, 120), node_name="standoff_spacer_pack")
    p1 = f"{BASE}/02_layer_plates/standoffs_and_keys_kit.3mf"
    sc1.export(p1, file_type="3mf")
    bundles.append(p1)

    # 2. Wall Mounting Safety Tether, Bumper Pads & Backup Cleat Kit (04_wall_mounting)
    st = trimesh.load(f"{BASE}/04_wall_mounting/safety_tether_anchor.stl", force="mesh")
    cw = trimesh.load(f"{BASE}/04_wall_mounting/french_cleat_wall.stl", force="mesh")
    cb = trimesh.load(f"{BASE}/04_wall_mounting/french_cleat_board.stl", force="mesh")
    spad = trimesh.load(f"{BASE}/04_wall_mounting/wall_spacer_pad.stl", force="mesh")
    sc2 = trimesh.Scene()
    sc2.add_geometry(place_on_bed(st, 5, 5), node_name="safety_tether_1")
    sc2.add_geometry(place_on_bed(st, 48, 5), node_name="safety_tether_2")
    sc2.add_geometry(place_on_bed(spad, 92, 5), node_name="wall_spacer_pad_1")
    sc2.add_geometry(place_on_bed(spad, 132, 5), node_name="wall_spacer_pad_2")
    # Backup cleats oriented on-side (7.5 x 44 x 175 mm) per W22
    sc2.add_geometry(place_on_bed(cw, 5, 44), node_name="backup_cleat_wall_onside")
    sc2.add_geometry(place_on_bed(cb, 22, 44), node_name="backup_cleat_board_onside")
    p2 = f"{BASE}/04_wall_mounting/wall_mounting_kit.3mf"
    sc2.export(p2, file_type="3mf")
    bundles.append(p2)

    # 3. Frame Adapter & Service Feet Kit (05_frame_adapter)
    ac = trimesh.load(f"{BASE}/05_frame_adapter/frame_adapter_clip_corner.stl", force="mesh")
    as_ = trimesh.load(f"{BASE}/05_frame_adapter/frame_adapter_clip_straight.stl", force="mesh")
    sh = trimesh.load(f"{BASE}/05_frame_adapter/frame_spacer_shim_pack.stl", force="mesh")
    sf = trimesh.load(f"{BASE}/05_frame_adapter/frame_service_foot.stl", force="mesh")
    sc3 = trimesh.Scene()
    sc3.add_geometry(place_on_bed(ac, 5, 5), node_name="corner_clip_1")
    sc3.add_geometry(place_on_bed(ac, 70, 5), node_name="corner_clip_2")
    for i in range(4):
        sc3.add_geometry(place_on_bed(as_, 5 + i * 32, 70), node_name=f"straight_clip_{i+1}")
    sc3.add_geometry(place_on_bed(sh, 5, 105), node_name="shim_pack")
    sc3.add_geometry(place_on_bed(sf, 105, 105), node_name="service_foot_1")
    p3 = f"{BASE}/05_frame_adapter/frame_adapter_kit.3mf"
    sc3.export(p3, file_type="3mf")
    bundles.append(p3)

    # 4. Frame Extension Starter Plate (01_frame_extension)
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
    meshes = [scene] if isinstance(scene, trimesh.Trimesh) else list(scene.geometry.values())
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
        "worker": "W24",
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

    print(f"=== STL VALIDATION ({report['stls_passed']}/{report['total_stls']} PASS) ===")
    for r in stl_results:
        if not r["PASS"]:
            print(f"[FAIL] {r['file']} | {r['extents_mm']} | wt={r['watertight']}")
    print(f"=== 3MF BUNDLE VALIDATION ({report['3mfs_passed']}/{report['total_3mfs']} PASS) ===")
    for r in mf_results:
        st = "PASS" if r["PASS"] else "FAIL"
        print(f"[{st}] {r['file']:52s} | {r['extents_mm']} | parts={r['submeshes']} | wt={r['all_watertight']}")

    if not all_pass:
        sys.exit(1)


if __name__ == "__main__":
    main()
