#!/usr/bin/env python3
"""
Generate three publication-grade engineering assembly drawings (PNG + SVG)
for HUMAN ON DISPLAY (W6 Structural Package):
  1. exploded_assembly.{png,svg}
  2. cross_section_z_stack.{png,svg}
  3. layout_zones_914x610.{png,svg}
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Polygon, FancyBboxPatch, FancyArrowPatch

OUT = "/home/ubuntu/work/structure/06_drawings"
os.makedirs(OUT, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#333333"

# ============================================================================
# DRAWING 1: Exploded Axonometric Assembly View
# ============================================================================
def make_exploded():
    fig, ax = plt.subplots(figsize=(15, 9.5), dpi=180)
    ax.set_xlim(-2, 20)
    ax.set_ylim(-1.2, 11.5)
    ax.axis("off")
    fig.patch.set_facecolor("#fafafa")

    ax.text(0.0, 11.0, "HUMAN ON DISPLAY — EXPLODED STRUCTURAL ASSEMBLY (914 x 610 x 90 mm)",
            fontsize=14, fontweight="bold", color="#111")
    ax.text(0.0, 10.55, "Zero-woodwork layered architecture: store-cut MDF boards + A1-Mini printed frame extension, plates, rear modules & adjustable frame clips",
            fontsize=9.5, color="#444")

    # Isometric projection helper: (x_board 0..9, y_board 0..6, z_exploded) -> (px, py)
    def iso(x, y, z):
        px = 0.55 * x + 0.18 * y + 1.05 * z
        py = 0.10 * x + 0.52 * y + 0.22 * z
        return (px, py)

    def draw_plate(z, w, h, fc, ec, alpha=0.88, lw=1.2, holes=None, hollow=False, border=0.55):
        pts = [iso(0, 0, z), iso(w, 0, z), iso(w, h, z), iso(0, h, z)]
        if not hollow:
            ax.add_patch(Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, alpha=alpha, lw=lw))
        else:
            # Draw 4 frame strips
            strips = [
                [(0,0),(w,0),(w,border),(0,border)],
                [(0,h-border),(w,h-border),(w,h),(0,h)],
                [(0,border),(border,border),(border,h-border),(0,h-border)],
                [(w-border,border),(w,border),(w,h-border),(w-border,h-border)],
            ]
            for st in strips:
                ax.add_patch(Polygon([iso(a, b, z) for a, b in st], closed=True,
                                     facecolor=fc, edgecolor=ec, alpha=alpha, lw=lw))
        if holes:
            for (hx, hy, hw, hh) in holes:
                hpts = [iso(hx, hy, z), iso(hx+hw, hy, z), iso(hx+hw, hy+hh, z), iso(hx, hy+hh, z)]
                ax.add_patch(Polygon(hpts, closed=True, facecolor="#fafafa", edgecolor=ec, alpha=0.95, lw=0.9, ls="--"))

    W, H = 6.2, 4.1
    layers = [
        (0.0,  "1. WALL + FRENCH CLEAT", "4x 150mm cleat (600mm)\n450mm AU studs + tether", "#d9d9d9", "#555", False, None),
        (1.9,  "2. BACKING BOARD (9mm)", "900x600 store-cut MDF\nRemovable rear service door", "#c9a679", "#6e4e26", False, None),
        (3.8,  "3. REAR SERVICE CAVITY", "30mm deep: Pump (L) |\nMotors | Electronics (R)", "#e8eef5", "#3b6998", True, None),
        (5.7,  "4. FRAME EXTENSION", "20 matte-black segments\nDovetail+M3, chimney vents", "#2b2b2b", "#000000", True, None),
        (7.6,  "5. MAIN BOARD (6mm)", "900x600 store-cut MDF\n25mm grid (via drill jig)", "#b89365", "#5c3f1c", False, None),
        (9.5,  "6. PLATE 1 (MID, Z=67)", "3.5mm tiled plates + 10mm\nstandoffs + splice keys", "#6c7a89", "#2c3e50", False,
               [(0.9,1.8,1.2,1.3), (2.4,2.2,1.1,0.9), (4.2,0.8,1.3,1.5)]),
        (11.4, "7. PLATE 2 (FRONT, Z=80)", "3.0mm tiled plates + 20mm\nstandoffs, wide cutouts", "#8c9aa8", "#2c3e50", False,
               [(0.7,1.4,2.0,1.9), (3.8,0.6,1.8,2.0)]),
        (13.3, "8. KMART FRAME + CLIPS", "61x91.5cm wood-look MDF\n+/-5mm adj. corner/edge clips", "#6e472b", "#2e1a0c", True, None),
    ]

    # Guide axis lines through corners
    for (cx, cy) in [(0, 0), (W, 0), (W, H), (0, H)]:
        p0 = iso(cx, cy, 0.0)
        p1 = iso(cx, cy, 13.3)
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color="#bbbbbb", ls=":", lw=0.8, zorder=0)

    for idx, (z, title, sub, fc, ec, hollow, holes) in enumerate(layers):
        draw_plate(z, W, H, fc, ec, alpha=0.88 if not hollow else 0.92, lw=1.3, holes=holes, hollow=hollow,
                   border=0.55 if idx != 7 else 0.42)
        # Add detail elements on Layer 1 (cleat) & Layer 3 (cavity modules)
        if idx == 0:
            # French cleat bar
            cpts = [iso(1.1, 2.9, z), iso(5.1, 2.9, z), iso(5.1, 3.35, z), iso(1.1, 3.35, z)]
            ax.add_patch(Polygon(cpts, closed=True, facecolor="#4a90d9", edgecolor="#1b4f72", lw=1.2))
            # Safety tether
            tpts = [iso(2.8, 2.1, z), iso(3.4, 2.1, z), iso(3.4, 2.4, z), iso(2.8, 2.4, z)]
            ax.add_patch(Polygon(tpts, closed=True, facecolor="#d9534f", edgecolor="#78281f", lw=1.0))
        elif idx == 2:
            # Wet zone pump (left)
            ppts = [iso(0.7, 0.9, z), iso(2.0, 0.9, z), iso(2.0, 2.1, z), iso(0.7, 2.1, z)]
            ax.add_patch(Polygon(ppts, closed=True, facecolor="#d9534f", edgecolor="#78281f", alpha=0.85, lw=1.1))
            # Dry zone electronics tray (right)
            epts = [iso(3.8, 2.1, z), iso(5.5, 2.1, z), iso(5.5, 3.5, z), iso(3.8, 3.5, z)]
            ax.add_patch(Polygon(epts, closed=True, facecolor="#2ecc71", edgecolor="#145a32", alpha=0.85, lw=1.1))
            # Motors (center)
            for mx, my in [(2.5, 2.8), (3.1, 1.3)]:
                mpts = [iso(mx, my, z), iso(mx+0.7, my, z), iso(mx+0.7, my+0.5, z), iso(mx, my+0.5, z)]
                ax.add_patch(Polygon(mpts, closed=True, facecolor="#f39c12", edgecolor="#7e5109", alpha=0.9, lw=1.0))

        # Stagger callouts top & bottom to avoid any overlap
        if idx % 2 == 0:
            anchor = iso(W*0.35, 0, z)
            tx, ty = anchor[0] - 0.1, -0.15 if idx < 4 else 0.95 + (idx-4)*0.4
            ty = -0.65 + (idx // 2) * 0.68
            ax.annotate(f"{title}\n{sub}", xy=anchor, xytext=(tx, ty),
                        fontsize=7.6, fontweight="bold", color="#1a1a1a",
                        ha="left", va="top",
                        arrowprops=dict(arrowstyle="-|>", color="#555", lw=0.9),
                        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#bbb", lw=0.7))
        else:
            anchor = iso(W*0.55, H, z)
            tx, ty = anchor[0] - 0.7, 7.1 + ((idx - 1) // 2) * 0.72
            ax.annotate(f"{title}\n{sub}", xy=anchor, xytext=(tx, ty),
                        fontsize=7.6, fontweight="bold", color="#1a1a1a",
                        ha="left", va="bottom",
                        arrowprops=dict(arrowstyle="-|>", color="#555", lw=0.9),
                        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#bbb", lw=0.7))

    # Legend for Rear Cavity color coding (placed cleanly in upper-left open space)
    ax.text(0.1, 8.9, "Rear Cavity Zones:\n  Red = Peristaltic Pump (Wet)\n  Green = Electronics Tray (Dry)\n  Orange = N20 / 25mm Motors",
            fontsize=8.2, color="#222", bbox=dict(boxstyle="round,pad=0.45", fc="#fff", ec="#888"))

    plt.tight_layout()
    fig.savefig(f"{OUT}/exploded_assembly.png", dpi=180)
    fig.savefig(f"{OUT}/exploded_assembly.svg")
    plt.close(fig)

# ============================================================================
# DRAWING 2: Exact Dimensioned Cross-Section Z-Stack (Z = 0 to 90 mm)
# ============================================================================
def make_cross_section():
    fig, ax = plt.subplots(figsize=(14, 7.8), dpi=180)
    ax.set_xlim(-34, 128)
    ax.set_ylim(-16, 118)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("#fafafa")

    ax.text(-15, 112, "CROSS-SECTION Z-STACK (WALL Z=0 mm TO KMART FRAME FACE Z=90 mm)",
            fontsize=13, fontweight="bold", color="#111")
    ax.text(-15, 106.5, "Vertical section near top/bottom perimeter showing hidden French cleat recess, capture channels, chimney ventilation & adjustable frame clip",
            fontsize=9, color="#444")

    # Wall at Z = -8..0
    ax.add_patch(patches.Rectangle((-10, 0), 10, 96, fc="#dcdcdc", ec="#444", hatch="///", lw=1.2))
    ax.text(-5, 48, "WALL\n(Z=0)", rotation=90, ha="center", va="center", fontsize=9, fontweight="bold", color="#333")

    # Printed Frame Extension (Top perimeter profile shown at Y=72..90, Z=0..75)
    # Outer wall at Y=90 (thickness 4.5 mm -> Y=85.5..90)
    ext_poly = [
        (0, 90), (75, 90), (75, 72), (62, 72), (58, 85.5), (51.5, 85.5),
        (51.5, 72), (49.5, 72), (45.5, 82.5), (31.5, 82.5), (27.5, 72),
        (21.5, 72), (21.5, 85.5), (12, 85.5), (12, 76), (0, 76)
    ]
    ax.add_patch(Polygon(ext_poly, closed=True, fc="#2d2d2d", ec="#000", lw=1.3))
    ax.text(37.5, 93, "Printed Frame Extension (75 mm deep, matte black PLA/PETG)", ha="center", fontsize=8.5, fontweight="bold")

    # Chimney ventilation slot through top extension wall
    ax.add_patch(Polygon([(32, 90.5), (38, 90.5), (41, 82), (35, 82)], closed=True, fc="#ffebcc", ec="#cc6600", lw=1.0, ls="--"))
    ax.annotate("Chimney Exhaust Vent\n(angled light/dust baffle)", xy=(36, 89), xytext=(45, 98),
                fontsize=7.8, color="#994d00", fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="#cc6600", lw=1.0))

    # Rear Retainer Clip at Z=0..12, Y=62..82
    ret_poly = [(0, 82), (4.5, 82), (4.5, 74), (12, 74), (12, 62), (0, 62)]
    ax.add_patch(Polygon(ret_poly, closed=True, fc="#5dade2", ec="#1b4f72", lw=1.1))
    ax.annotate("Removable Rear\nRetainer Clip (M3)", xy=(2, 70), xytext=(-33, 72),
                fontsize=7.8, color="#1b4f72", fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="#1b4f72", lw=0.9))

    # Wall French Cleat (Z=0..10) & Piece French Cleat (Z=2..12)
    ax.add_patch(Polygon([(0, 26), (10, 26), (10, 44), (0, 54)], closed=True, fc="#4a90d9", ec="#1b4f72", lw=1.1))
    ax.add_patch(Polygon([(12, 60), (2, 60), (2, 54), (12, 44)], closed=True, fc="#85c1e9", ec="#1b4f72", lw=1.1))
    ax.text(6, 17, "Hidden 10mm\nFrench Cleat\n(Z=0..12)", ha="center", fontsize=7.5, color="#1b4f72", fontweight="bold")

    # 9 mm Backing Board (Z=12..21, Y=5..85)
    ax.add_patch(patches.Rectangle((12, 5), 9, 80, fc="#c9a679", ec="#6e4e26", lw=1.2))
    ax.text(16.5, 38, "9mm Backing\nBoard (MDF)", rotation=90, ha="center", va="center", fontsize=8, fontweight="bold", color="#3b260c")

    # 30 mm Rear Service Cavity (Z=21.5..51.5)
    ax.add_patch(patches.Rectangle((21.5, 5), 30, 67, fc="#eef5fc", ec="#8ab4d8", ls=":", lw=1.0))
    # Electronics / Motor box mounted to BACK of main board
    ax.add_patch(patches.Rectangle((35.5, 22), 16, 36, fc="#2ecc71", ec="#145a32", alpha=0.85, lw=1.1))
    ax.text(43.5, 40, "Electronics Tray\n/ Motors / Pump\n(mounted to\nMain Board)", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#0b3d1e")
    # 30 mm Cavity Anti-Sag Standoff
    ax.add_patch(patches.Rectangle((21.5, 8), 30, 8, fc="#95a5a6", ec="#2c3e50", lw=1.0))
    ax.text(36.5, 12, "30mm Cavity Brace", ha="center", va="center", fontsize=7, fontweight="bold", color="#111")

    # 6 mm Main Board (Z=51.5..57.5, Y=5..85)
    ax.add_patch(patches.Rectangle((51.5, 5), 6, 80, fc="#b89365", ec="#5c3f1c", lw=1.2))
    ax.text(54.5, 42, "6mm Main Board", rotation=90, ha="center", va="center", fontsize=8, fontweight="bold", color="#2d1d08")

    # 10 mm Standoff + Plate 1 (Mid Layer, Z=67.5..71)
    ax.add_patch(patches.Rectangle((57.5, 24), 10, 7, fc="#7f8c8d", ec="#2c3e50", lw=1.0))
    ax.add_patch(patches.Rectangle((67.5, 10), 3.5, 58, fc="#6c7a89", ec="#1c2833", lw=1.1))
    ax.text(69.2, 42, "Plate 1 (3.5mm)", rotation=90, ha="center", va="center", fontsize=7.5, fontweight="bold", color="#fff")

    # 10 mm stacked (20 mm total) Standoff + Plate 2 (Front Layer, Z=80..83)
    ax.add_patch(patches.Rectangle((71, 24), 9, 7, fc="#7f8c8d", ec="#2c3e50", lw=1.0))
    ax.add_patch(patches.Rectangle((80, 12), 3.0, 54, fc="#8c9aa8", ec="#1c2833", lw=1.1))
    ax.text(81.5, 42, "Plate 2 (3mm)", rotation=90, ha="center", va="center", fontsize=7.5, fontweight="bold", color="#111")

    # Organs / Gears in half-relief (Z=83..94)
    ax.add_patch(patches.FancyBboxPatch((83.5, 22), 10, 34, boxstyle="round,pad=1.5", fc="#c0392b", ec="#641e16", alpha=0.82, lw=1.2))
    ax.text(88.5, 39, "Half-Relief\nOrgans &\nFront Gears", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#fff")

    # Kmart Frame (Z=75..90, Y=76..93, stepped 3 mm proud of extension)
    ax.add_patch(patches.Rectangle((75, 76), 15, 17, fc="#7d4e2d", ec="#2e1a0c", lw=1.4))
    ax.text(82.5, 84.5, "Kmart\nFrame\n(15mm)", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#fff")

    # Adjustable Frame Face Adapter Clip (Z=70.5..75, Y=64..86)
    ax.add_patch(patches.Rectangle((70.5, 65), 4.5, 22, fc="#f39c12", ec="#7e5109", lw=1.1))
    ax.annotate("Adj. Frame Adapter Clip\n(+/-5mm slot + M3 insert)", xy=(72.8, 70), xytext=(94, 72),
                fontsize=8, color="#7e5109", fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="#7e5109", lw=1.0))

    # Z-Axis dimension scale bar along bottom (Y = -8)
    z_ticks = [(0, "0"), (12, "12"), (21.5, "21.5"), (51.5, "51.5"), (57.5, "57.5"), (67.5, "67.5"), (80, "80"), (90, "90 mm")]
    ax.plot([0, 90], [-5, -5], color="#111", lw=1.3)
    for zv, lbl in z_ticks:
        ax.plot([zv, zv], [-7, -3], color="#111", lw=1.2)
        ax.text(zv, -11, lbl, ha="center", va="top", fontsize=7.5, fontweight="bold")
    ax.text(45, -14.5, "Z-AXIS DISTANCE FROM WALL (mm)", ha="center", fontsize=8.5, fontweight="bold", color="#333")

    plt.tight_layout()
    fig.savefig(f"{OUT}/cross_section_z_stack.png", dpi=180)
    fig.savefig(f"{OUT}/cross_section_z_stack.svg")
    plt.close(fig)

# ============================================================================
# DRAWING 3: Top-Down 914 x 610 mm Structural Layout & Wet/Dry Zones
# ============================================================================
def make_layout_zones():
    fig, ax = plt.subplots(figsize=(14, 9.2), dpi=180)
    ax.set_xlim(-55, 975)
    ax.set_ylim(-65, 675)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("#fafafa")

    ax.text(0, 650, "STRUCTURAL LAYOUT MAP (914 x 610 mm LANDSCAPE — VIEWED FROM FRONT)",
            fontsize=13, fontweight="bold", color="#111")
    ax.text(0, 628, "20 modular frame segments | 600mm French cleat (450mm AU studs) | Wet/Dry rear cavity separation | 6x4 A1-Mini plate grid (150x150mm)",
            fontsize=9, color="#444")

    # Outer Frame Extension 914 x 610 (Y=0 bottom, Y=610 top)
    ax.add_patch(patches.Rectangle((0, 0), 914, 610, fc="#f2efe9", ec="#111", lw=2.0))

    # Draw 20 frame segments around perimeter (18 mm thick wall)
    ca = 82.0
    # 4 Corners
    corners = [(0,0,ca,18),(0,0,18,ca), (914-ca,0,ca,18),(914-18,0,18,ca),
               (0,610-18,ca,18),(0,610-ca,18,ca), (914-ca,610-18,ca,18),(914-18,610-ca,18,ca)]
    for (x,y,w,h) in corners:
        ax.add_patch(patches.Rectangle((x,y), w, h, fc="#2c3e50", ec="#fff", lw=0.8))
    # 5 Top & 5 Bottom Horizontal Segments (150 mm each)
    for i in range(5):
        sx = ca + i * 150.0
        # Top: center 3 vented (i=1,2,3)
        fc_t = "#d35400" if i in (1, 2, 3) else "#444"
        ax.add_patch(patches.Rectangle((sx, 610-18), 150, 18, fc=fc_t, ec="#fff", lw=0.8))
        lbl_t = "VENT EXH" if i in (1,2,3) else "H-SEG"
        ax.text(sx+75, 601, lbl_t, ha="center", va="center", fontsize=6.5, color="#fff", fontweight="bold")
        # Bottom: i=1,3 vented intake, i=4 cable notch
        fc_b = "#2980b9" if i in (1, 3) else ("#8e44ad" if i == 4 else "#444")
        ax.add_patch(patches.Rectangle((sx, 0), 150, 18, fc=fc_b, ec="#fff", lw=0.8))
        lbl_b = "VENT IN" if i in (1,3) else ("CABLE" if i == 4 else "H-SEG")
        ax.text(sx+75, 9, lbl_b, ha="center", va="center", fontsize=6.5, color="#fff", fontweight="bold")
    # 3 Left & 3 Right Vertical Segments (148.67 mm each)
    for i in range(3):
        sy = ca + i * 148.67
        ax.add_patch(patches.Rectangle((0, sy), 18, 148.67, fc="#555", ec="#fff", lw=0.8))
        ax.add_patch(patches.Rectangle((914-18, sy), 18, 148.67, fc="#555", ec="#fff", lw=0.8))

    # 6x4 Tile Grid (150 x 150 mm) inside 900 x 600 board (offset X=7, Y=5)
    for gx in range(7, 908, 150):
        ax.plot([gx, gx], [5, 605], color="#aaaaaa", ls="--", lw=0.7)
    for gy in range(5, 606, 150):
        ax.plot([7, 907], [gy, gy], color="#aaaaaa", ls="--", lw=0.7)

    # Rear French Cleat (600 mm centered: X=157..757, Y=460..508)
    ax.add_patch(patches.Rectangle((157, 462), 600, 48, fc="#3498db", ec="#1b4f72", alpha=0.35, lw=1.5))
    ax.text(457, 486, "REAR FRENCH CLEAT (4x 150mm = 600mm span)  |  450mm AU STUDS AT X=232 & X=682",
            ha="center", va="center", fontsize=8, fontweight="bold", color="#154360")
    for sx in (232, 682):
        ax.plot(sx, 486, marker="o", ms=9, mfc="none", mec="#1b4f72", mew=2)

    # Safety Tether Anchor (X=457, Y=420)
    ax.plot(457, 420, marker="^", ms=10, mfc="#e74c3c", mec="#78281f", mew=1.5)
    ax.text(457, 400, "Safety Tether Anchor", ha="center", fontsize=7.5, fontweight="bold", color="#922b21")

    # Rear Cavity Wet Zone (Left/Lower-Left: Peristaltic Pump)
    ax.add_patch(FancyBboxPatch((65, 85), 140, 115, boxstyle="round,pad=4", fc="#fadbd8", ec="#c0392b", lw=1.6))
    ax.text(135, 142, "WET ZONE (REAR)\nPeristaltic Pump\nDrip Catch Tray\n(isolated from elec.)",
            ha="center", va="center", fontsize=8, fontweight="bold", color="#78281f")

    # Rear Cavity Dry Zone (Right: Electronics Tray)
    ax.add_patch(FancyBboxPatch((680, 260), 175, 125, boxstyle="round,pad=4", fc="#d4efdf", ec="#1e8449", lw=1.6))
    ax.text(767, 322, "DRY ZONE (REAR)\nElectronics Tray\nESP32 + PCA9685 +\n12V/5V Buck + Off Sw.",
            ha="center", va="center", fontsize=8, fontweight="bold", color="#145a32")

    # 30 mm Cavity Anti-Sag Standoffs (6x internal load-sharing columns, clear of trays & cutouts)
    standoff_pts = [(285, 225), (457, 200), (615, 225), (285, 385), (457, 360), (615, 385)]
    for (sx, sy) in standoff_pts:
        ax.add_patch(patches.Circle((sx, sy), 11, fc="#7f8c8d", ec="#2c3e50", lw=1.2))
        ax.text(sx, sy-22, "30mm Brace", ha="center", fontsize=6.5, color="#2c3e50", fontweight="bold")

    # D5 Front Organ Cutout Zones (note: flip SVG y-down to CAD y-up: y_cad = 610 - y_svg)
    organs = [
        (190, 610-240, 75, 90, "HEART + RIBCAGE"),
        (370, 610-140, 60, 48, "DOMINANT EYE"),
        (440, 610-330, 80, 56, "HIDDEN EYE INLET"),
        (540, 610-280, 55, 82, "BELLOWS"),
        (710, 610-440, 85, 110, "BIG LUNG"),
        (400, 610-470, 95, 65, "SMALL LUNG"),
        (855, 610-140, 50, 95, "THROAT"),
    ]
    for (ox, oy, ow, oh, lbl) in organs:
        ax.add_patch(patches.Ellipse((ox, oy), ow, oh, fc="none", ec="#8e44ad", ls="-.", lw=1.5))
        ax.text(ox, oy, lbl, ha="center", va="center", fontsize=7, fontweight="bold", color="#5b2c6f")

    # Outer dimension callouts
    ax.annotate("", xy=(0, -30), xytext=(914, -30), arrowprops=dict(arrowstyle="<->", color="#111", lw=1.2))
    ax.text(457, -45, "914.0 mm (2x 82mm corners + 5x 150mm horiz segments)", ha="center", fontsize=9, fontweight="bold")
    ax.annotate("", xy=(-30, 0), xytext=(-30, 610), arrowprops=dict(arrowstyle="<->", color="#111", lw=1.2))
    ax.text(-44, 305, "610.0 mm (2x 82mm + 3x 148.67mm)", rotation=90, ha="center", va="center", fontsize=9, fontweight="bold")

    plt.tight_layout()
    fig.savefig(f"{OUT}/layout_zones_914x610.png", dpi=180)
    fig.savefig(f"{OUT}/layout_zones_914x610.svg")
    plt.close(fig)

if __name__ == "__main__":
    make_exploded()
    make_cross_section()
    make_layout_zones()
    print("All 6 assembly drawings (PNG + SVG) generated in", OUT)
