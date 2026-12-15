"""
Shaded 3D STL renderer (no GPU required) + engineering plots for PNEUMATICS.md.
Uses trimesh + matplotlib Poly3DCollection with directional Lambertian shading.
"""

import math
import os
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

STL_ROOT = "/home/ubuntu/work/human-on-display/cad/pneumatics/stl"
RENDER_DIR = "/home/ubuntu/work/human-on-display/cad/pneumatics/renders"
os.makedirs(RENDER_DIR, exist_ok=True)


def render_mesh_on_ax(ax, mesh: trimesh.Trimesh, color_rgb=(0.65, 0.70, 0.75), elev=26, azim=-52, title="", max_faces=65000, zoom=0.50):
    """Render a trimesh with clean directional shading on a matplotlib 3D axes."""
    if len(mesh.faces) > max_faces:
        # Subsample only if gigantic; keep intact for crispness when <= max_faces
        step = max(1, len(mesh.faces) // max_faces)
        faces = mesh.faces[::step]
        normals = mesh.face_normals[::step]
    else:
        faces = mesh.faces
        normals = mesh.face_normals

    verts = mesh.vertices
    tris = verts[faces]

    # Two-light studio shading (key light + fill light)
    l1 = np.array([0.45, -0.55, 0.70]); l1 /= np.linalg.norm(l1)
    l2 = np.array([-0.60, 0.40, 0.50]); l2 /= np.linalg.norm(l2)
    diff1 = np.clip(normals @ l1, 0.0, 1.0)
    diff2 = np.clip(normals @ l2, 0.0, 1.0)
    intensity = 0.24 + 0.62 * diff1 + 0.22 * diff2
    intensity = np.clip(intensity, 0.15, 1.0)

    base = np.array(color_rgb, dtype=np.float64)
    face_colors = np.clip(intensity[:, None] * base[None, :], 0.0, 1.0)
    rgba = np.hstack([face_colors, np.ones((len(face_colors), 1))])

    poly = Poly3DCollection(tris, facecolors=rgba, edgecolor="none", linewidths=0.0, antialiased=False)
    ax.add_collection3d(poly)

    # Equal aspect ratio bounding box
    bmin, bmax = mesh.bounds
    center = (bmin + bmax) / 2.0
    span = np.max(bmax - bmin) * zoom
    ax.set_xlim(center[0] - span, center[0] + span)
    ax.set_ylim(center[1] - span, center[1] + span)
    ax.set_zlim(center[2] - span, center[2] + span)
    ax.view_init(elev=elev, azim=azim)
    ax.set_box_aspect([1, 1, 1])
    ax.set_facecolor("#16181d")
    ax.set_axis_off()
    if title:
        ax.set_title(title, color="#e8eaed", fontsize=11, fontweight="bold", pad=6)


def render_multi_view(stl_path: str, out_png: str, main_title: str, color=(0.72, 0.68, 0.62), views=None):
    mesh = trimesh.load(stl_path, force="mesh")
    if views is None:
        views = [
            ("Front-Isometric", 24, -55),
            ("Front Elevation", 0, -90),
            ("Side / Depth Profile", 8, 0),
        ]
    fig = plt.figure(figsize=(15, 5.2), facecolor="#16181d")
    fig.suptitle(main_title, color="#f1f3f4", fontsize=14, fontweight="bold", y=0.97)
    for idx, (label, elev, azim) in enumerate(views, 1):
        ax = fig.add_subplot(1, len(views), idx, projection="3d")
        render_mesh_on_ax(ax, mesh, color_rgb=color, elev=elev, azim=azim, title=label)
    dims = mesh.bounds[1] - mesh.bounds[0]
    fig.text(
        0.5, 0.02,
        f"Bounding Box: {dims[0]:.1f} x {dims[1]:.1f} x {dims[2]:.1f} mm  |  Triangles: {len(mesh.faces):,}  |  Watertight: {mesh.is_watertight}",
        ha="center", color="#9aa0a6", fontsize=10,
    )
    plt.tight_layout(rect=[0, 0.05, 1, 0.93])
    plt.savefig(out_png, dpi=150, facecolor="#16181d")
    plt.close(fig)
    print(f"Rendered {out_png}")


def render_component_grid(items: list, out_png: str, title: str, cols: int = 3):
    rows = math.ceil(len(items) / cols)
    fig = plt.figure(figsize=(5.0 * cols, 4.4 * rows), facecolor="#16181d")
    fig.suptitle(title, color="#f1f3f4", fontsize=15, fontweight="bold", y=0.98)
    for idx, (rel_path, label, col, elev, azim) in enumerate(items, 1):
        mesh = trimesh.load(os.path.join(STL_ROOT, rel_path), force="mesh")
        dims = mesh.bounds[1] - mesh.bounds[0]
        ax = fig.add_subplot(rows, cols, idx, projection="3d")
        render_mesh_on_ax(
            ax, mesh, color_rgb=col, elev=elev, azim=azim,
            title=f"{label}\n({dims[0]:.0f}x{dims[1]:.0f}x{dims[2]:.0f} mm)",
        )
    plt.tight_layout(rect=[0, 0.01, 1, 0.94])
    plt.savefig(out_png, dpi=140, facecolor="#16181d")
    plt.close(fig)
    print(f"Rendered {out_png}")


def make_engineering_plots():
    """Generate breathing-cycle shaping & crank torque-margin engineering charts."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.0), facecolor="#16181d")
    for ax in (ax1, ax2):
        ax.set_facecolor("#1e2128")
        ax.tick_params(colors="#d0d4dc")
        ax.spines["bottom"].set_color("#4a505c")
        ax.spines["left"].set_color("#4a505c")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(True, color="#2f3440", linestyle="--", linewidth=0.7)

    # Plot 1: Shaped Breathing Cycle (Calm vs Tense) with Big/Small Lung Phase Offset
    t = np.linspace(0, 10.0, 1000)

    def breath_wave(t_arr, period, inhale_frac, hold_frac, exhale_frac, lag=0.0):
        tau = ((t_arr - lag) % period) / period
        y = np.zeros_like(tau)
        for i, u in enumerate(tau):
            if u < inhale_frac:
                # Fast smooth inhale (motor high speed)
                s = u / inhale_frac
                y[i] = 0.5 * (1 - math.cos(math.pi * s))
            elif u < inhale_frac + hold_frac:
                y[i] = 1.0
            elif u < inhale_frac + hold_frac + exhale_frac:
                # Slow exponential-like exhale (motor slow return + bleed valve), normalized to 0 at s=1
                s = (u - inhale_frac - hold_frac) / exhale_frac
                y[i] = (math.exp(-3.5 * s) - math.exp(-3.5)) / (1.0 - math.exp(-3.5))
            else:
                y[i] = 0.0
        return y * 15.0  # mm forward inflation

    big_calm = breath_wave(t, period=6.5, inhale_frac=0.22, hold_frac=0.05, exhale_frac=0.50, lag=0.0)
    sml_calm = breath_wave(t, period=6.5, inhale_frac=0.22, hold_frac=0.05, exhale_frac=0.50, lag=0.35) * 0.93
    big_tense = breath_wave(t, period=2.2, inhale_frac=0.28, hold_frac=0.04, exhale_frac=0.52, lag=0.0)

    ax1.plot(t, big_calm, color="#e06c75", lw=2.3, label="Big Lung — Idle/Calm (9.2 bpm)")
    ax1.plot(t, sml_calm, color="#e5c07b", lw=2.0, ls="--", label="Small Lung — Idle (0.35s phase lag)")
    ax1.plot(t, big_tense, color="#61afef", lw=1.7, alpha=0.85, label="Big Lung — Tense/Fear (27 bpm)")
    ax1.axhline(15.0, color="#98c379", ls=":", lw=1.2, label="Target ~15 mm inflation")
    ax1.set_title("Breathing Cycle Shaping (Variable Motor Speed + Leak Valve)", color="#f1f3f4", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Time (s)", color="#d0d4dc")
    ax1.set_ylabel("Forward Lung Inflation (mm)", color="#d0d4dc")
    ax1.set_ylim(-0.8, 17.5)
    ax1.legend(facecolor="#252932", edgecolor="#4a505c", labelcolor="#e8eaed", fontsize=8.5, loc="upper right")

    # Plot 2: Crank Torque vs Crank Angle & Anti-Stall Margin
    theta = np.linspace(0, 360, 361)
    rad = np.radians(theta)
    rc = 0.022  # 22 mm crank radius
    A_eff = 0.002778  # 27.78 cm2 (122.23 mL / 4.4 cm)
    # Compression stroke is 0..180 deg: displacement x = rc*(1 - cos(theta))
    disp_frac = 0.5 * (1.0 - np.cos(rad))
    # Pressure rises on compression (0..180), decays on return (180..360)
    p_nom = np.where(theta <= 180, 1000.0 * disp_frac, 400.0 * disp_frac)
    p_max = np.where(theta <= 180, 3500.0 * disp_frac, 1100.0 * disp_frac)
    f_tpu = 6.0 * disp_frac  # TPU elastic return force
    f_fric = 1.5
    # Effective moment arm = rc * |sin(theta)| (with slight conrod obliquity factor 1 + (rc/L)*cos(theta))
    arm = rc * np.abs(np.sin(rad)) * (1.0 + (22.0 / 70.0) * np.cos(rad))
    t_nom = (p_nom * A_eff + 0.75 * f_tpu + 1.2) * arm
    t_max = (p_max * A_eff + f_tpu + f_fric) * arm

    ax2.plot(theta, t_nom, color="#98c379", lw=2.3, label="Nominal Load (Shore 00-30, 1.0 kPa)")
    ax2.plot(theta, t_max, color="#e06c75", lw=2.3, label="Worst-Case Load (Shore 10A, 3.5 kPa)")
    ax2.axhline(0.68, color="#61afef", ls="--", lw=1.8, label="Motor Rated Torque @ Crank (0.68 N·m, 2:1)")
    ax2.axhline(0.83, color="#c678dd", ls=":", lw=1.8, label="Available @ 35% PWM Crawl (0.83 N·m)")
    ax2.fill_between(theta, t_max, 0.83, where=(0.83 > t_max), color="#98c379", alpha=0.10)
    ax2.set_title("Crank Torque vs Angle & Anti-Stall Margin (r = 22 mm)", color="#f1f3f4", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Crank Angle (deg) — [0-180: Inhale | 180-360: Exhale]", color="#d0d4dc")
    ax2.set_ylabel("Torque at Crank Gear Shaft (N·m)", color="#d0d4dc")
    ax2.set_xlim(0, 360)
    ax2.set_ylim(0, 1.05)
    ax2.legend(facecolor="#252932", edgecolor="#4a505c", labelcolor="#e8eaed", fontsize=8.5, loc="upper right")

    plt.tight_layout()
    out_path = os.path.join(RENDER_DIR, "engineering_plots.png")
    plt.savefig(out_path, dpi=150, facecolor="#16181d")
    plt.close(fig)
    print(f"Rendered {out_path}")


if __name__ == "__main__":
    # 1. Full Part A Assembly multi-view (XY = board plane, Z = depth off board)
    render_multi_view(
        os.path.join(STL_ROOT, "assemblies/ASM_lung_drive_complete.stl"),
        os.path.join(RENDER_DIR, "ASM_lung_drive_views.png"),
        "Part A — Lung Drive System Assembly (Crank + Rocker + Flat Bellows + Y-Manifold)",
        color=(0.74, 0.69, 0.63),
        views=[
            ("Front-Isometric (Board Plane)", 52, -62),
            ("Front Elevation (Wall View)", 89, -90),
            ("Depth Profile (Z = 31 mm max)", 8, -90),
        ],
    )

    # 2. Part A individual components grid
    render_component_grid(
        [
            ("lung_drive/A01_lung_bellows_tpu.stl", "A01: 7-Pleat Lung Bellows (TPU)", (0.55, 0.38, 0.36), 24, -48),
            ("lung_drive/A02_bellows_base_frame_petg.stl", "A02: Base Frame & Guides (PETG)", (0.64, 0.68, 0.72), 28, -55),
            ("lung_drive/A03_bellows_moving_platen_petg.stl", "A03: Moving Platen (PETG)", (0.68, 0.72, 0.76), 28, -45),
            ("lung_drive/A04_crank_drive_gear_24t_petg.stl", "A04: 24T Herringbone Crank Gear", (0.76, 0.68, 0.54), 32, -45),
            ("lung_drive/A05_motor_pinion_12t_petg.stl", "A05: 12T Motor Pinion (4mm D)", (0.76, 0.68, 0.54), 32, -45),
            ("lung_drive/A08_airway_y_manifold_petg.stl", "A08: Y-Manifold + Leak & Phase Ports", (0.62, 0.72, 0.68), 32, -55),
        ],
        os.path.join(RENDER_DIR, "part_a_components.png"),
        "Part A — Key Printable Lung-Drive Components (All Fit 180x180x180 mm A1 Mini)",
        cols=3,
    )

    # 3. Full Part B Voice Machine multi-view
    render_multi_view(
        os.path.join(STL_ROOT, "assemblies/ASM_throat_voice_complete.stl"),
        os.path.join(RENDER_DIR, "ASM_throat_voice_views.png"),
        "Part B — Disconnected Throat Voice Machinery (Mini Bellows + Reed Box + Slipped Slack Belt)",
        color=(0.75, 0.64, 0.50),
        views=[("Front-Isometric", 30, -50), ("Front Face", 8, -90), ("Side Profile", 15, 10)],
    )

    # 4. Part B individual components grid (Voice Machine + Throat Strain + Valve Wheel)
    render_component_grid(
        [
            ("throat_voice/B02_voice_mini_bellows_tpu.stl", "B02: Mini Voice Bellows (TPU)", (0.55, 0.38, 0.36), 25, -45),
            ("throat_voice/B03_voice_reed_box_petg.stl", "B03: Organ Reed Box + Trachea Port", (0.78, 0.66, 0.48), 28, -50),
            ("throat_voice/B05_voice_slipped_belt_tpu.stl", "B05: Slipped Slack Belt (TPU)", (0.42, 0.44, 0.48), 45, -60),
            ("throat_voice/B06_throat_strain_collar_petg.stl", "B06: Throat Strain Armor Plates", (0.64, 0.66, 0.70), 28, -50),
            ("throat_voice/B07_throat_servo_cam_mount_petg.stl", "B07: Rear 9g Servo + Eccentric Cam", (0.60, 0.68, 0.74), 35, -50),
            ("assemblies/ASM_artery_valve_complete.stl", "B08: Artery Valve Wheel (CLOSED)", (0.78, 0.44, 0.42), 28, -45),
        ],
        os.path.join(RENDER_DIR, "part_b_components.png"),
        "Part B — Throat Voice Machine, Silent Strain Collar & Closed Artery Valve",
        cols=3,
    )

    # 5. Engineering plots
    make_engineering_plots()
