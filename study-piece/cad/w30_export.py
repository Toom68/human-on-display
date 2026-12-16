#!/usr/bin/env python3
"""
HUMAN ON DISPLAY - STUDY EDITION (A4) - W30 export + validation pipeline.

1. Re-solves/validates the layout (layout/study_layout.py --check-scad).
2. Exports every W30 part from scad/w30_study_edition.scad with OpenSCAD + BOSL2.
3. Validates each STL with the repo validators: cad/gears/gears_gen.validate_mesh (trimesh:
   watertight, winding, volume, A1 Mini fit) + admesh (as cad/ribcage/build_and_validate.py).
4. Interference checks in assembly position (manifold3d booleans): static parts vs each other,
   vs the swept envelope of every live gear, vs eye housing / lung; fused fossil mesh phase.
5. Packs A1 Mini plates (cad/gears/export_and_validate.pack_a1_mini_plates), writes plate STLs,
   validates them, and estimates filament (print/scripts/print_pipeline.estimate_part_grams).

Writes stl/*.stl (W30 parts + plate_4.. plates) and W30_VALIDATION.md / stl/w30_validation.json.
Usage: python3 w30_export.py [--skip-export]
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import trimesh
import manifold3d as m3d

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
SCAD = os.path.join(HERE, "scad", "w30_study_edition.scad")
STL = os.path.join(HERE, "stl")
RAW = os.path.join(HERE, "stl", "_w30_assembly_frame")
sys.path.insert(0, os.path.join(REPO, "cad", "gears"))
sys.path.insert(0, os.path.join(REPO, "print", "scripts"))
from gears_gen import validate_mesh                    # noqa: E402
from export_and_validate import pack_a1_mini_plates    # noqa: E402
from print_pipeline import estimate_part_grams         # noqa: E402

G_PER_HR = 28.0        # print_pipeline volumetric fallback rate (PLA+)
G_PER_HR_FINE = 18.0   # pessimistic rate for 0.16 mm gear plates

# stl name, SCAD PART, qty, frame ("asm" = modelled in assembly position), walls, infill %
PARTS = [
    ("gear_G8_idler_24T",        "G8",          1, "origin", 4, 35),
    ("gear_G9_idler_24T",        "G9",          1, "origin", 4, 35),
    ("gear_G10_idler_20T",       "G10",         1, "origin", 4, 35),
    ("w30_carrier_A",            "CARRIER_A",   1, "asm",    3, 20),
    ("w30_carrier_B",            "CARRIER_B",   1, "asm",    3, 20),
    ("w30_island_A_F1_F2",       "ISLAND_A",    1, "asm",    3, 15),
    ("w30_island_B_F3_F4_G7",    "ISLAND_B",    1, "asm",    3, 15),
    ("w30_island_C_F5",          "ISLAND_C",    1, "asm",    3, 15),
    ("w30_eye_pressure_collar",  "EYE_COLLAR",  1, "asm",    2, 15),
    ("w30_bl_spill_armature",    "BL_SPILL",    1, "asm",    2, 15),
    ("w30_idler_axle_pin",       "AXLE_PIN",    3, "origin", 4, 100),
    ("w30_vessel_clip_3mm",      "VESSEL_CLIP", 20, "origin", 2, 100),
]
CHECK_ONLY = ["FOSSIL_F1", "FOSSIL_F2", "FOSSIL_F3", "FOSSIL_F4", "FOSSIL_G7", "LIVE_SWEPT"]

# W17 parts still used by the Study Edition (unchanged files) - for the full print budget
W17_REUSED = [
    ("gear_G1_driver_16T", 1, 4, 35), ("gear_G2_idler_24T", 1, 4, 35), ("gear_G3_crank_28T", 1, 4, 35),
    ("gear_G4_idler_20T", 1, 4, 35), ("gear_G5_intermittent_18T", 1, 4, 35), ("gear_G6_occluder_22T", 1, 4, 35),
    ("gear_test_coupon", 1, 3, 20), ("eye_eyeball_25mm", 1, 3, 20), ("eye_gimbal_ring", 1, 4, 35),
    ("eye_housing_base", 1, 3, 20), ("mini_lung_crank_link", 1, 4, 35), ("membrane_master_mould", 1, 3, 20),
    ("membrane_clamp_ring", 1, 3, 20), ("membrane_backplate", 1, 3, 20),
    ("frame_box_quad_A", 2, 3, 20), ("frame_box_quad_B", 2, 3, 20),
]
W17_SUPERSEDED = ["gear_carrier_plate (-> w30_carrier_A + w30_carrier_B)",
                  "gear_G7_jammed_static_20T (-> fused on w30_island_B_F3_F4_G7, mirrored helix)",
                  "plate_2_carrier_and_mould (print membrane_master_mould.stl alone)"]


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def export(part):
    out = os.path.join(RAW, part + ".stl")
    code, _, err = sh(["openscad", "-D", f'PART="{part}"', "-o", out, SCAD])
    if code != 0 or "ERROR" in err or "WARNING" in err:
        raise SystemExit(f"OpenSCAD export failed for {part}:\n{err[-2000:]}")
    return part


def admesh(path):
    _, out, _ = sh(["admesh", path])
    keys = ["Degenerate facets", "Edges fixed", "Facets removed", "Facets added", "Facets reversed",
            "Backwards edges", "Normals fixed"]
    res = {k: int(m.group(1)) for k in keys if (m := re.search(rf"{k}\s*:\s*(\d+)", out))}
    parts = re.search(r"Number of parts\s*:\s*(\d+)", out)
    res["parts"] = int(parts.group(1)) if parts else -1
    return res


def to_manifold(tm):
    return m3d.Manifold(m3d.Mesh(vert_properties=np.asarray(tm.vertices, np.float32),
                                 tri_verts=np.asarray(tm.faces, np.uint32)))


def ivol(a, b):
    return (a ^ b).volume() if hasattr(a, "__xor__") else m3d.Manifold.intersection(a, b).volume()


def validate_file(path, name):
    # same convention as cad/ribcage/build_and_validate.py: rewrite stale STL facet normals first
    _, pre, _ = sh(["admesh", path])
    if re.search(r"Normals fixed\s*:\s*[1-9]", pre):
        sh(["admesh", "--no-check", "--normal-values", f"--write-binary-stl={path}", path])
    tm = trimesh.load_mesh(path, force="mesh")
    info = validate_mesh(tm, name)
    ad = admesh(path)
    info["admesh"] = ad
    info["admesh_clean"] = all(v == 0 for k, v in ad.items() if k != "parts")
    info["passed"] = bool(info["passed"] and info["admesh_clean"])
    return tm, info


def main():
    os.makedirs(RAW, exist_ok=True)
    log = []
    p = lambda s="": (print(s), log.append(s))  # noqa: E731

    code, out, err = sh([sys.executable, os.path.join(HERE, "layout", "study_layout.py"), "--check-scad"])
    p("## Layout solver (layout/study_layout.py --check-scad)\n```")
    for line in out.strip().splitlines():
        p(line)
    p("```")
    layout_ok = code == 0 and "LAYOUT VALID" in out and "FAIL" not in out

    if "--skip-export" not in sys.argv:
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
            list(ex.map(export, [pt[1] for pt in PARTS] + CHECK_ONLY))

    # --- per-part validation + print-orientation STLs ------------------------------
    asm, items, rows, grams_total = {}, [], [], 0.0
    p("\n## Part STLs (trimesh validate_mesh + admesh)\n")
    p("| STL | qty | extents (mm) | watertight | volume (cm3) | admesh clean | est. g (each) | PASS |")
    p("|---|---:|---|---|---:|---|---:|---|")
    all_ok = layout_ok
    for name, part, qty, frame, walls, infill in PARTS:
        raw = trimesh.load_mesh(os.path.join(RAW, part + ".stl"), force="mesh")
        asm[part] = raw
        tm = raw.copy()
        tm.apply_translation(-tm.bounds[0])          # bed origin, flat face on z=0
        path = os.path.join(STL, name + ".stl")
        tm.export(path)
        tm, info = validate_file(path, name)
        ext = tuple(info["extents_mm"])
        g = estimate_part_grams(info["volume_mm3"] / 1000.0, "PLA+", walls, infill, "gyroid", ext)
        grams_total += g * qty
        all_ok &= info["passed"]
        items.append({"stl": name, "qty": qty, "extents_mm": info["extents_mm"]})
        rows.append({**info, "qty": qty, "est_g_each": g})
        p(f"| `{name}.stl` | {qty} | {ext[0]} x {ext[1]} x {ext[2]} | {info['is_watertight']} | "
          f"{info['volume_mm3'] / 1000:.2f} | {info['admesh_clean']} | {g} | {'PASS' if info['passed'] else 'FAIL'} |")

    # --- interference in assembly position ------------------------------------
    p("\n## Interference checks (assembly position, manifold3d boolean intersection volume)\n```")
    M = {k: to_manifold(asm[k]) for k in asm if PARTS and k not in ("G8", "G9", "G10", "AXLE_PIN", "VESSEL_CLIP")}
    for k in CHECK_ONLY:
        M[k] = to_manifold(trimesh.load_mesh(os.path.join(RAW, k + ".stl"), force="mesh"))
    static = ["CARRIER_A", "CARRIER_B", "ISLAND_A", "ISLAND_B", "ISLAND_C", "EYE_COLLAR", "BL_SPILL"]
    lay = json.load(open(os.path.join(HERE, "layout", "study_layout.json")))
    g1 = lay["G1_board"]
    # real W17 eye_housing_base mesh (origin = eye axis), not just its bbox
    ex, ey = lay["eye"]["axis"][0] - g1[0], g1[1] - lay["eye"]["axis"][1]
    eye = trimesh.load_mesh(os.path.join(STL, "eye_housing_base.stl"), force="mesh"); eye.apply_translation([ex, ey, 0])
    lx, ly = lay["lung"]["c"][0] - g1[0], g1[1] - lay["lung"]["c"][1]
    lung = trimesh.creation.cylinder(radius=lay["lung"]["r"], height=12, sections=96); lung.apply_translation([lx, ly, 6])
    M["EYE_HOUSING"], M["LUNG_CLAMP"] = to_manifold(eye), to_manifold(lung)
    worst = 0.0
    checks = [(a, b) for i, a in enumerate(static) for b in static[i + 1:]]
    checks += [(a, "LIVE_SWEPT") for a in static] + [(a, "EYE_HOUSING") for a in static] + [(a, "LUNG_CLAMP") for a in static]
    checks += [("EYE_HOUSING", "LIVE_SWEPT"), ("LUNG_CLAMP", "LIVE_SWEPT")]
    for a, b in checks:
        v = ivol(M[a], M[b])
        worst = max(worst, v)
        if v > 1e-3:
            p(f"FAIL {a} x {b}: {v:.3f} mm3 overlap")
    clash_ok = worst <= 1e-3
    p(f"{'PASS' if clash_ok else 'FAIL'} {len(checks)} static/static, static/live-swept, static/eye, static/lung, eye/live-swept, lung/live-swept "
      f"pairs: max overlap {worst:.4f} mm3")
    for a, b in [("FOSSIL_F1", "FOSSIL_F2"), ("FOSSIL_F3", "FOSSIL_F4"), ("FOSSIL_F4", "FOSSIL_G7")]:
        v = ivol(M[a], M[b])
        p(f"{'PASS' if v < 5.0 else 'FAIL'} fused fossil mesh phase {a[7:]}-{b[7:]}: tooth interpenetration "
          f"{v:.3f} mm3 (< 5 mm3 = teeth seated in gaps)")
        clash_ok &= v < 5.0
    p("```")
    all_ok &= clash_ok

    # --- plates -----------------------------------------------------------------
    plates = pack_a1_mini_plates(items)
    p("\n## W30 build plates (A1 Mini 180 x 180 x 180)\n")
    p("| Plate STL | parts | extents (mm) | watertight | admesh clean | est. g | est. time (28 / 18 g/h) | PASS |")
    p("|---|---|---|---|---|---:|---|---|")
    meshes = {it["stl"]: trimesh.load_mesh(os.path.join(STL, it["stl"] + ".stl"), force="mesh") for it in items}
    gmap = {r["name"]: r["est_g_each"] for r in rows}
    plate_rows = []
    for pl in plates:
        n = 3 + pl["plate_num"]
        parts = []
        for pt in pl["parts"]:
            m = meshes[pt["stl"]].copy()
            m.apply_translation([pt["x"], pt["y"], 0])
            parts.append(m)
        mesh = trimesh.util.concatenate(parts)
        names = sorted({pt["stl"] for pt in pl["parts"]})
        tag = "_".join(sorted({s.replace("w30_", "").split("_")[0] for s in names}))[:40]
        fname = f"plate_{n}_w30_{tag}"
        path = os.path.join(STL, fname + ".stl")
        mesh.export(path)
        _, info = validate_file(path, fname)
        g = round(sum(gmap[pt["stl"]] for pt in pl["parts"]), 1)
        t1, t2 = g / G_PER_HR, g / G_PER_HR_FINE
        all_ok &= info["passed"]
        counts = {}
        for pt in pl["parts"]:
            counts[pt["stl"]] = counts.get(pt["stl"], 0) + 1
        desc = ", ".join(f"{k}{' x' + str(v) if v > 1 else ''}" for k, v in counts.items())
        e = info["extents_mm"]
        p(f"| `{fname}.stl` | {desc} | {e[0]} x {e[1]} x {e[2]} | {info['is_watertight']} | {info['admesh_clean']} | "
          f"{g} | {t1:.1f}-{t2:.1f} h | {'PASS' if info['passed'] else 'FAIL'} |")
        plate_rows.append({**info, "parts": pl["parts"], "est_g": g, "est_h": [round(t1, 2), round(t2, 2)]})

    # --- full study-edition print budget -------------------------------------------
    w17_g = 0.0
    for name, qty, walls, infill in W17_REUSED:
        tm = trimesh.load_mesh(os.path.join(STL, name + ".stl"), force="mesh")
        w17_g += estimate_part_grams(tm.volume / 1000.0, "PLA+", walls, infill, "gyroid", tuple(tm.extents)) * qty
    tot = grams_total + w17_g
    p("\n## Filament / time budget (print_pipeline.estimate_part_grams, PLA+)\n")
    p(f"- W30 new parts: **{grams_total:.0f} g**, {grams_total / G_PER_HR:.1f}-{grams_total / G_PER_HR_FINE:.1f} h")
    p(f"- W17 parts reused unchanged: **{w17_g:.0f} g**, {w17_g / G_PER_HR:.1f}-{w17_g / G_PER_HR_FINE:.1f} h")
    p(f"- Study Edition total (PLA+, excl. optional TPU bellows): **{tot:.0f} g**, "
      f"{tot / G_PER_HR:.1f}-{tot / G_PER_HR_FINE:.1f} h")
    p("- Superseded (do not print): " + "; ".join(W17_SUPERSEDED))
    p(f"\n**OVERALL: {'PASS' if all_ok else 'FAIL'}**")

    with open(os.path.join(STL, "w30_validation.json"), "w") as f:
        json.dump({"parts": rows, "plates": plate_rows, "grams_w30": round(grams_total, 1),
                   "grams_w17_reused": round(w17_g, 1), "pass": all_ok}, f, indent=1, default=str)
    with open(os.path.join(HERE, "W30_VALIDATION.md"), "w") as f:
        f.write("# W30 Study Edition - CAD validation report\n\nGenerated by `study-piece/cad/w30_export.py`.\n\n")
        f.write("\n".join(log) + "\n")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
