"""
Master build, validation, and visual-render script for W11 Hydraulics Hardware CAD.
Exports every part to STL and 3MF, validates watertight/manifold/single-body/A1-Mini-bounds
via trimesh, writes validation_report.json, and renders isometric preview contact sheets.
"""

import importlib
import json
import os
import sys
import time
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SRC_DIR)
STL_DIR = os.path.join(ROOT_DIR, "stl")
THREEMF_DIR = os.path.join(ROOT_DIR, "3mf")
RENDER_DIR = os.path.join(ROOT_DIR, "renders")
sys.path.insert(0, SRC_DIR)

import cad_lib as C

MODULES = [
    "01_pipe_clamps",
    "02_junction_blocks",
    "03_throat_valve",
    "04_pump_and_bulkhead",
    "05_fill_drain_reservoir",
    "06_drip_containment",
    "07_pulse_chambers",
]


def render_contact_sheet(part_records, out_png, title):
    n = len(part_records)
    cols = 4
    rows = int(np.ceil(n / cols))
    fig = plt.figure(figsize=(cols * 4.0, rows * 3.6), dpi=130)
    fig.suptitle(title, fontsize=14, fontweight="bold", y=0.99)

    for idx, rec in enumerate(part_records):
        ax = fig.add_subplot(rows, cols, idx + 1, projection="3d")
        mesh = trimesh.load(rec["stl"], force="mesh")

        verts = mesh.vertices
        faces_disp = mesh.faces

        tris = verts[faces_disp]
        # Simple directional shading for crisp 3D depth perception
        v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
        normals = np.cross(v1 - v0, v2 - v0)
        norms = np.linalg.norm(normals, axis=1, keepdims=True)
        normals = np.divide(normals, np.where(norms == 0, 1.0, norms))
        light = np.array([0.4, -0.5, 0.76])
        light /= np.linalg.norm(light)
        shade = np.clip(0.32 + 0.68 * np.abs(normals @ light), 0.2, 1.0)

        is_tpu = "TPU" in rec["material"]
        base_rgb = np.array([0.85, 0.42, 0.20]) if is_tpu else np.array([0.28, 0.34, 0.42])
        colors = np.column_stack([base_rgb[0] * shade, base_rgb[1] * shade, base_rgb[2] * shade, np.ones_like(shade)])

        poly = Poly3DCollection(tris, facecolors=colors, edgecolors="none", linewidths=0.0)
        ax.add_collection3d(poly)

        bb = mesh.bounds
        centre = 0.5 * (bb[0] + bb[1])
        half = 0.55 * float(np.max(mesh.extents))
        ax.set_xlim(centre[0] - half, centre[0] + half)
        ax.set_ylim(centre[1] - half, centre[1] + half)
        ax.set_zlim(centre[2] - half, centre[2] + half)
        ax.view_init(elev=26, azim=-55)
        ax.set_axis_off()
        ext = rec["extents_mm"]
        status = "PASS" if rec["pass"] else "FAIL"
        ax.set_title(
            f"{rec['name']}\n[{rec['material']}] {ext[0]:.0f}x{ext[1]:.0f}x{ext[2]:.0f}mm ({status})",
            fontsize=8.5,
            pad=2,
        )

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(out_png)
    plt.close(fig)


def main():
    os.makedirs(STL_DIR, exist_ok=True)
    os.makedirs(THREEMF_DIR, exist_ok=True)
    os.makedirs(RENDER_DIR, exist_ok=True)

    t0 = time.time()
    all_results = []
    for mod_name in MODULES:
        mod = importlib.import_module(mod_name)
        parts = mod.get_parts()
        for name, manifold_obj, material in parts:
            res = C.export_and_validate(manifold_obj, name, STL_DIR, THREEMF_DIR, material=material)
            all_results.append(res)
            tag = "PASS" if res["pass"] else "FAIL"
            ext = res["extents_mm"]
            print(
                f"[{tag}] {name:28s} | {material:12s} | "
                f"{ext[0]:5.1f}x{ext[1]:5.1f}x{ext[2]:5.1f} mm | "
                f"vol={res['volume_cm3']:5.2f} cm3 | bodies={res['body_count']} | "
                f"wt={res['watertight']} wind={res['winding_consistent']}"
            )

    # Save JSON report
    report_path = os.path.join(ROOT_DIR, "validation_report.json")
    with open(report_path, "w") as f:
        json.dump(all_results, f, indent=2)

    # Render 3 visual contact sheets
    g1 = [r for r in all_results if r["name"].startswith(("01_", "02_"))]
    g2 = [r for r in all_results if r["name"].startswith(("03_", "04_"))]
    g3 = [r for r in all_results if r["name"].startswith(("05_", "06_"))]
    g4 = [r for r in all_results if r["name"].startswith("07_")]
    render_contact_sheet(g1, os.path.join(RENDER_DIR, "sheet_1_clamps_junctions.png"), "W11 Hydraulics — Pipe Clamps & Industrial Junction Blocks")
    render_contact_sheet(g2, os.path.join(RENDER_DIR, "sheet_2_valve_pump_bulkhead.png"), "W11 Hydraulics — Throat Valve, Pump Mount & Bulkheads")
    render_contact_sheet(g3, os.path.join(RENDER_DIR, "sheet_3_fill_drain_reservoir_drip.png"), "W11 Hydraulics — Fill/Bleed, Drain, Reservoir & Drip Containment")
    render_contact_sheet(g4, os.path.join(RENDER_DIR, "sheet_4_pulse_chambers_and_guide.png"), "W11 + W23 Hydraulics — R2 Aneurysm Pulse Chambers & 180-deg Anti-Kink Guide")

    n_pass = sum(1 for r in all_results if r["pass"])
    n_tot = len(all_results)
    print(f"\n=== SUMMARY: {n_pass}/{n_tot} parts PASSED strict trimesh validation in {time.time() - t0:.1f}s ===")
    if n_pass != n_tot:
        sys.exit(1)


if __name__ == "__main__":
    main()
