#!/usr/bin/env python3
"""
STL Exporter, Deduplicator, Manifold Validator, A1 Mini Plate Packer & 3D Renderer
Project: HUMAN ON DISPLAY (Worker W5 — Gear System)

Reads layout/gear_layout.json, deduplicates identical gears, generates and exports
all unique STLs (gears, motor pinions, mechanisms, shaft spacers), reloads every
STL from disk to validate watertight/manifold/A1-Mini bounds via trimesh, packs
all print instances onto 180x180 mm Bambu Lab A1 Mini plates, and renders 3D
preview sheets of key parts.
"""

import json
import math
import os
from collections import defaultdict
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from gears_gen import (
    make_gear,
    make_occluding_eye_gear,
    make_motor_pinion,
    make_shaft_spacer,
    make_slip_clutch_flange,
    make_slip_clutch_tpu_pad,
    make_slip_clutch_spring_cap,
    manifold_to_trimesh,
    validate_mesh,
    A1_MINI_MAX_MM,
)
from mechanisms_gen import (
    make_escape_wheel,
    make_escapement_anchor,
    make_cam_lobe,
    make_cam_follower_arm,
    make_worm_screw,
    make_worm_wheel,
    make_worm_bracket,
    make_sprocket,
    make_chain_link,
    make_timing_pulley,
    make_spoked_flywheel,
    make_needle_valve_body,
    make_needle_valve_knob,
    make_tumbling_counter_frame,
    make_tumbling_counter_drum,
)


def gear_signature(g: dict) -> tuple:
    return (
        g["gear_type"],
        round(g["module"], 2),
        int(g["teeth"]),
        int(g["helix_sign"]),
        round(g["thickness"], 1),
        g["bore_type"],
        round(g["bore_dia"], 2),
        g["motor_type"] or "none",
        bool(g["crank_pin"]),
        tuple(g["broken_teeth"]),
    )


def signature_to_filename(sig: tuple) -> str:
    gtype, m, z, hsign, t, btype, bdia, mtype, crank, broken = sig
    h_tag = "p" if hsign > 0 else ("n" if hsign < 0 else "0")
    if gtype == "occluder":
        return f"anchor_rev4_occluder_5t_z{z}.stl"
    if gtype == "escape_wheel":
        return f"mech_escape_wheel_{z}t.stl"
    if gtype == "worm_wheel":
        return f"mech_worm_wheel_m{m}_z{z}.stl"
    if gtype == "sprocket":
        return f"mech_sprocket_{z}t_p8.stl"
    if gtype == "pulley":
        return f"mech_voice_pulley_{z}t_htd3m.stl"
    if mtype != "none":
        return f"pinion_{mtype}_m{m}_z{z}_{h_tag}_t{int(t)}.stl"
    if btype == "trapped_eye_ring":
        return f"anchor_trapped_eye_m{m}_z{z}_{h_tag}.stl"
    if crank:
        return f"anchor_bellows_crank_m{m}_z{z}_{h_tag}.stl"
    if broken:
        return f"gear_jammed_broken_m{m}_z{z}.stl"
    short = {"herringbone": "hb", "helical": "hel", "spur": "spur"}.get(gtype, gtype)
    return f"gear_{short}_m{m}_z{z}_{h_tag}_t{int(t)}_b{bdia}.stl"


def build_manifold_for_signature(sig: tuple):
    gtype, m, z, hsign, t, btype, bdia, mtype, crank, broken = sig
    if gtype == "occluder":
        return make_occluding_eye_gear(drive_module=m, drive_teeth=z, bore_diameter=bdia)
    if gtype == "escape_wheel":
        return make_escape_wheel(teeth=z, thickness=t, bore_diameter=bdia)
    if gtype == "worm_wheel":
        return make_worm_wheel(module=m, teeth=z, thickness=t, bore_diameter=bdia)
    if gtype == "sprocket":
        return make_sprocket(teeth=z, thickness=t, bore_diameter=bdia)
    if gtype == "pulley":
        return make_timing_pulley(teeth=z, bore_diameter=bdia)
    if mtype != "none":
        return make_motor_pinion(
            motor_type=mtype, module=m, teeth=z, thickness=t,
            gear_type=gtype, helix_angle=hsign * 20.0, clamp=False,
        )
    if btype == "trapped_eye_ring":
        return make_gear(
            module=m, teeth=z, thickness=t, gear_type=gtype,
            helix_angle=hsign * 20.0, trapped_eye_cutout_r=21.0,
        )
    return make_gear(
        module=m, teeth=z, thickness=t, gear_type=gtype,
        helix_angle=hsign * 20.0, bore_diameter=bdia,
        crank_pin=(16.0, 4.0, 10.0) if crank else None,
        broken_teeth=list(broken) if broken else None,
    )


def pack_a1_mini_plates(items: list[dict], bed_size: float = 180.0,
                        margin: float = 6.0, gap: float = 4.0) -> list[dict]:
    """
    Simple deterministic shelf bin-packing of rectangular bounding boxes onto
    180 x 180 mm Bambu Lab A1 Mini build plates.
    """
    usable = bed_size - 2.0 * margin
    # Expand by quantity and sort descending by max dimension
    expanded = []
    for it in items:
        w, h = it["extents_mm"][0], it["extents_mm"][1]
        for idx in range(it["qty"]):
            expanded.append({
                "stl": it["stl"],
                "w": w, "h": h, "z": it["extents_mm"][2],
                "inst": idx + 1,
            })
    expanded.sort(key=lambda x: max(x["w"], x["h"]), reverse=True)

    plates = []
    for part in expanded:
        placed = False
        pw, ph = part["w"], part["h"]
        for pl in plates:
            # Try existing shelves
            for sh in pl["shelves"]:
                if sh["x_cursor"] + pw <= usable and ph <= sh["height"]:
                    pl["parts"].append({
                        "stl": part["stl"],
                        "x": round(margin + sh["x_cursor"], 1),
                        "y": round(margin + sh["y_base"], 1),
                        "w": round(pw, 1), "h": round(ph, 1), "z": round(part["z"], 1),
                    })
                    sh["x_cursor"] += pw + gap
                    placed = True
                    break
            if placed:
                break
            # Try new shelf on this plate
            if pl["y_cursor"] + ph <= usable:
                sh = {"y_base": pl["y_cursor"], "height": ph, "x_cursor": pw + gap}
                pl["shelves"].append(sh)
                pl["y_cursor"] += ph + gap
                pl["parts"].append({
                    "stl": part["stl"],
                    "x": round(margin, 1),
                    "y": round(margin + sh["y_base"], 1),
                    "w": round(pw, 1), "h": round(ph, 1), "z": round(part["z"], 1),
                })
                placed = True
                break
        if not placed:
            sh = {"y_base": 0.0, "height": ph, "x_cursor": pw + gap}
            plates.append({
                "plate_num": len(plates) + 1,
                "shelves": [sh],
                "y_cursor": ph + gap,
                "parts": [{
                    "stl": part["stl"],
                    "x": round(margin, 1), "y": round(margin, 1),
                    "w": round(pw, 1), "h": round(ph, 1), "z": round(part["z"], 1),
                }],
            })

    # Clean output structure
    out = []
    for pl in plates:
        max_z = max(p["z"] for p in pl["parts"])
        out.append({
            "plate_num": pl["plate_num"],
            "part_count": len(pl["parts"]),
            "max_z_mm": round(max_z, 1),
            "parts": pl["parts"],
        })
    return out


def plot_plates(plates: list[dict], out_path: str):
    n = len(plates)
    cols = min(4, n)
    rows = math.ceil(n / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(4.2 * cols, 4.4 * rows), dpi=140)
    fig.patch.set_facecolor("#111111")
    axes_flat = np.atleast_1d(axes).ravel()

    cmap = plt.cm.tab20
    for idx, ax in enumerate(axes_flat):
        ax.set_facecolor("#1c1c1e")
        if idx >= n:
            ax.axis("off")
            continue
        pl = plates[idx]
        ax.add_patch(patches.Rectangle((0, 0), 180, 180, fill=False, edgecolor="#e2e8f0", lw=1.6))
        ax.add_patch(patches.Rectangle((6, 6), 168, 168, fill=False, edgecolor="#4a5568", lw=0.8, ls="--"))
        for j, p in enumerate(pl["parts"]):
            col = cmap(j % 20)
            ax.add_patch(patches.Rectangle((p["x"], p["y"]), p["w"], p["h"],
                                           facecolor=col, edgecolor="#ffffff", alpha=0.72, lw=0.7))
            short = p["stl"].replace(".stl", "").replace("gear_", "").replace("mech_", "")
            if len(short) > 14:
                short = short[:13] + "…"
            ax.text(p["x"] + p["w"] / 2, p["y"] + p["h"] / 2, short,
                    fontsize=5.2, color="#ffffff", ha="center", va="center", fontweight="bold")
        ax.set_xlim(-5, 185)
        ax.set_ylim(-5, 185)
        ax.set_aspect("equal")
        ax.set_title(f"Plate {pl['plate_num']} ({pl['part_count']} parts, Zmax={pl['max_z_mm']}mm)",
                     color="#f7fafc", fontsize=9, fontweight="bold")
        ax.tick_params(colors="#a0aec0", labelsize=7)

    fig.suptitle("Bambu Lab A1 Mini (180 x 180 mm) — Print Plate Packing Plan (4mm spacing)",
                 color="#ffffff", fontsize=12, fontweight="bold", y=0.995)
    plt.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def render_stl_grid(stl_items: list[tuple[str, str]], title: str, out_path: str, elev=32, azim=38):
    """Render a 2x3 or 2x4 grid of 3D shaded STL previews using matplotlib Poly3DCollection."""
    n = len(stl_items)
    cols = min(4, n)
    rows = math.ceil(n / cols)
    fig = plt.figure(figsize=(4.4 * cols, 4.0 * rows), dpi=140)
    fig.patch.set_facecolor("#121214")
    light_dir = np.array([0.45, -0.55, 0.70])
    light_dir /= np.linalg.norm(light_dir)

    for idx, (label, path) in enumerate(stl_items):
        ax = fig.add_subplot(rows, cols, idx + 1, projection="3d")
        ax.set_facecolor("#1b1c20")
        tm = trimesh.load(path, force="mesh")
        # Center at origin
        verts = tm.vertices - tm.bounding_box.centroid
        faces = tm.faces
        # Subsample only if enormous (>18k faces) for fast crisp plotting
        if len(faces) > 18000:
            step = max(1, len(faces) // 12000)
            faces = faces[::step]
        tris = verts[faces]
        normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        norms = np.linalg.norm(normals, axis=1, keepdims=True)
        normals = np.divide(normals, np.maximum(norms, 1e-9))
        shade = np.clip(0.30 + 0.70 * np.abs(normals @ light_dir), 0.15, 1.0)
        # Warm steel-bronze tint
        colors = np.column_stack([shade * 0.82, shade * 0.74, shade * 0.64, np.ones_like(shade)])

        poly = Poly3DCollection(tris, facecolors=colors, edgecolor="none", antialiased=False)
        ax.add_collection3d(poly)
        ext = tm.bounding_box.extents
        r = 0.55 * max(ext)
        ax.set_xlim(-r, r)
        ax.set_ylim(-r, r)
        ax.set_zlim(-r, r)
        ax.view_init(elev=elev, azim=azim)
        ax.set_axis_off()
        ax.set_title(f"{label}\n({ext[0]:.1f}×{ext[1]:.1f}×{ext[2]:.1f} mm)",
                     color="#f7fafc", fontsize=8.5, fontweight="bold", pad=2)

    fig.suptitle(title, color="#ffffff", fontsize=12, fontweight="bold", y=0.99)
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    layout_path = os.path.join(base_dir, "layout", "gear_layout.json")
    stl_dir = os.path.join(base_dir, "stl")
    render_dir = os.path.join(base_dir, "renders")
    os.makedirs(stl_dir, exist_ok=True)
    os.makedirs(render_dir, exist_ok=True)
    # Remove stale STLs (e.g. deleted duplicate bellows crank & legacy JGA25/N20 pinions)
    for old_f in os.listdir(stl_dir):
        if old_f.endswith(".stl"):
            os.remove(os.path.join(stl_dir, old_f))

    with open(layout_path) as f:
        layout = json.load(f)

    # 1. Deduplicate all gears from layout
    sig_map = defaultdict(list)
    for g in layout["gears"]:
        sig_map[gear_signature(g)].append(g["id"])

    export_queue = []  # (filename, manifold, qty, used_by)
    for sig, ids in sorted(sig_map.items(), key=lambda kv: signature_to_filename(kv[0])):
        fname = signature_to_filename(sig)
        man = build_manifold_for_signature(sig)
        export_queue.append((fname, man, len(ids), ids))

    # 2. Add auxiliary mechanism parts, 28BYJ clamp alt, R3-B9 slip clutches, W29 mechanisms, and reconciled spacers
    n_p0 = sum(1 for g in layout["gears"] if g["plane"] == 0 and g["motor_type"] is None)
    n_p1 = sum(1 for g in layout["gears"] if g["plane"] == 1 and g["motor_type"] is None)
    n_p2 = sum(1 for g in layout["gears"] if g["plane"] == 2 and g["motor_type"] is None)
    extras = [
        ("mech_escapement_anchor.stl", make_escapement_anchor(), 1, ["MECH_escapement_anchor"]),
        ("mech_cam_lobe_2l.stl", make_cam_lobe(), 1, ["MECH_cam_tapper"]),
        ("mech_cam_follower_arm.stl", make_cam_follower_arm(), 1, ["MECH_cam_tapper"]),
        ("mech_worm_screw_m2.stl", make_worm_screw(), 1, ["MECH_worm_drive"]),
        ("mech_worm_bracket.stl", make_worm_bracket(), 1, ["MECH_worm_drive"]),
        ("mech_chain_link_8mm.stl", make_chain_link(), 46, ["MECH_chain_run"]),
        # W29 Compression Pass Mechanisms (Flywheel, Needle Valve, 3-Drum Tumbling Counter)
        ("mech_flywheel_spoked_d76.stl", make_spoked_flywheel(), 1, ["MECH_flywheel_upper"]),
        ("mech_needle_valve_body.stl", make_needle_valve_body(), 1, ["MECH_needle_valve"]),
        ("mech_needle_valve_knob.stl", make_needle_valve_knob(), 1, ["MECH_needle_valve"]),
        ("mech_tumbling_counter_frame.stl", make_tumbling_counter_frame(), 1, ["MECH_tumbling_counter"]),
        ("mech_tumbling_counter_drum.stl", make_tumbling_counter_drum(), 3, ["MECH_tumbling_counter"]),
        ("pinion_28BYJ_clamp_m2.0_z12_n.stl",
         make_motor_pinion("28BYJ", module=2.0, teeth=12, thickness=7.0, helix_angle=-20.0, clamp=True),
         1, ["ALT_28BYJ_clamp_pinion"]),
        # R3-B9 Pinch-Safety Friction Slip-Clutch Kits (for M1_01_big_drive, M3_01_rev4_occluder, W9_A04_crank)
        ("slip_clutch_flange_m4.stl",
         make_slip_clutch_flange(outer_dia=26.0, bore_dia=4.2, bore_type="round"),
         2, ["M1_01_big_drive", "M3_01_rev4_occluder"]),
        ("slip_clutch_flange_6mmD.stl",
         make_slip_clutch_flange(outer_dia=32.0, bore_dia=6.15, bore_type="d_shaft", d_flat=5.6),
         1, ["W9_A04_crank_gear"]),
        ("slip_clutch_tpu_pad_24mm.stl",
         make_slip_clutch_tpu_pad(outer_dia=24.0, inner_dia=10.2, thickness=2.0),
         6, ["M1_01_big_drive", "M3_01_rev4_occluder", "W9_A04_crank_gear"]),
        ("slip_clutch_spring_cap_m4.stl",
         make_slip_clutch_spring_cap(outer_dia=24.0, bore_dia=4.3, height=6.5),
         3, ["M1_01_big_drive", "M3_01_rev4_occluder", "W9_A04_crank_gear"]),
        # Reconciled W5+W6+W29 Plane Standoff Bushings (Z_base = 1.5, 14.5, 26.5 mm)
        ("spacer_p0_h1.5mm_m4.stl", make_shaft_spacer(4.0, 1.5), n_p0, ["Plane_0_standoffs"]),
        ("spacer_p1_h14.5mm_m4.stl", make_shaft_spacer(4.0, 14.5), n_p1, ["Plane_1_standoffs"]),
        ("spacer_p2_h26.5mm_m4.stl", make_shaft_spacer(4.0, 26.5), n_p2, ["Plane_2_standoffs"]),
    ]
    export_queue.extend(extras)

    # 3. Export every STL & reload from disk for independent trimesh manifold validation
    validation_results = []
    all_passed = True
    total_print_instances = 0

    for fname, man, qty, used_by in export_queue:
        fpath = os.path.join(stl_dir, fname)
        tm = manifold_to_trimesh(man)
        tm.export(fpath)
        # Reload from disk to verify serialized STL integrity
        reloaded = trimesh.load(fpath, force="mesh")
        res = validate_mesh(reloaded, fname, max_dim=A1_MINI_MAX_MM)
        res["qty"] = qty
        res["used_by"] = used_by
        res["file_size_kb"] = round(os.path.getsize(fpath) / 1024.0, 1)
        res["stl"] = fname
        validation_results.append(res)
        total_print_instances += qty
        if not res["passed"]:
            all_passed = False
            print(f"FAIL: {fname} -> {res}")

    print(f"Exported & validated {len(validation_results)} unique STLs ({total_print_instances} total print instances).")
    print(f"ALL STLs MANIFOLD & A1-MINI VALID: {all_passed}")

    # Save validation report
    val_report_path = os.path.join(base_dir, "layout", "stl_validation_report.json")
    with open(val_report_path, "w") as f:
        json.dump({
            "unique_stls": len(validation_results),
            "total_print_instances": total_print_instances,
            "all_passed": all_passed,
            "parts": validation_results,
        }, f, indent=2)

    # 4. Pack Bambu A1 Mini plates (gears + mechanisms; group small spacers/links cleanly)
    plates = pack_a1_mini_plates(validation_results)
    plates_json_path = os.path.join(base_dir, "layout", "print_plates_a1_mini.json")
    with open(plates_json_path, "w") as f:
        json.dump({"bed_mm": [180, 180], "total_plates": len(plates), "plates": plates}, f, indent=2)
    plates_png_path = os.path.join(base_dir, "layout", "print_plates_a1_mini.png")
    plot_plates(plates, plates_png_path)
    print(f"Packed {total_print_instances} parts onto {len(plates)} Bambu A1 Mini plates -> {plates_png_path}")

    # 5. Render 3D preview sheets of key gears, pinions, slip clutches, and mechanisms
    key_gears = [
        ("Big Drive M2.5 Z32\n(Herringbone)", os.path.join(stl_dir, "gear_hb_m2.5_z32_p_t7_b5.2.stl")),
        ("Trapped-Eye Ring\n(Hollow M2 Z32)", os.path.join(stl_dir, "anchor_trapped_eye_m2.0_z32_p.stl")),
        ("REV4 Eye Occluder\n(5 Wide Teeth + Z24)", os.path.join(stl_dir, "anchor_rev4_occluder_5t_z24.stl")),
        ("28BYJ-48 Pinion M2.5 Z12\n(5mm Double-Flat)", os.path.join(stl_dir, "pinion_28BYJ_m2.5_z12_n_t7.stl")),
        ("Slip-Clutch Flange\n(R3-B9 Pinch Safety)", os.path.join(stl_dir, "slip_clutch_flange_m4.stl")),
        ("Slip-Clutch TPU Pad\n(2mm Friction Washer)", os.path.join(stl_dir, "slip_clutch_tpu_pad_24mm.stl")),
        ("Slip-Clutch Spring Cap\n(M4 Preload Adjust)", os.path.join(stl_dir, "slip_clutch_spring_cap_m4.stl")),
        ("Flesh-Jammed Static\n(Stripped Teeth)", os.path.join(stl_dir, "gear_jammed_broken_m2.0_z26.stl")),
    ]
    render_stl_grid(
        key_gears,
        "HUMAN ON DISPLAY (W5+W23) — 3D Shaded Previews: Key Gears, 28BYJ Pinion & Slip Clutches",
        os.path.join(render_dir, "preview_gears_and_pinions.png"),
    )

    key_mechs = [
        ("Escape Wheel 15T\n(Heart Ratchet)", os.path.join(stl_dir, "mech_escape_wheel_15t.stl")),
        ("Escapement Anchor\n(Pallet Fork)", os.path.join(stl_dir, "mech_escapement_anchor.stl")),
        ("Cam-Tapper Lobe\n(2-Lobe Snail Drop)", os.path.join(stl_dir, "mech_cam_lobe_2l.stl")),
        ("Cam Follower Arm\n(Flesh Hammer)", os.path.join(stl_dir, "mech_cam_follower_arm.stl")),
        ("Worm Screw M2\n(Single-Start)", os.path.join(stl_dir, "mech_worm_screw_m2.stl")),
        ("Worm Wheel M2 Z20\n(20:1 Helical)", os.path.join(stl_dir, "mech_worm_wheel_m2.0_z20.stl")),
        ("Worm Pillow Bracket\n(M3 Mounts)", os.path.join(stl_dir, "mech_worm_bracket.stl")),
        ("Sprocket 12T + Voice Pulley\n(Sprocket 8mm Pitch)", os.path.join(stl_dir, "mech_sprocket_12t_p8.stl")),
    ]
    render_stl_grid(
        key_mechs,
        "HUMAN ON DISPLAY (W5) — 3D Shaded Previews: Printable Small Mechanisms",
        os.path.join(render_dir, "preview_mechanisms.png"),
    )
    print("Rendered 3D preview sheets in:", render_dir)


if __name__ == "__main__":
    main()
