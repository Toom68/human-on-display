#!/usr/bin/env python3
"""
W24 Builder — 04_wall_mounting STLs + Updated 1:1 Drilling Templates (SVG & PDF)
1. Regenerates 04_wall_mounting STLs (7.5 mm backup PETG cleats + strengthened M4 safety tether anchor)
2. Regenerates templates/wall_drilling_template.svg/.pdf for the COMMERCIAL Hangman 18" Aluminium Cleat
   (457 mm bar spanning 450 mm AU stud centres) + mandatory steel safety tether anchor.
3. Generates NEW templates/main_board_gear_drill_template.svg/.pdf with ALL 65 W5 gear shafts
   (from cad/gears/layout/gear_layout.json, canonical Y-down), 4 motor mount/cutout zones,
   6x4 tile standoff grid, and all organ/eye/pipe cutouts (from docs/integration_positions.json).
"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

import manifold3d as m3d
import numpy as np
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas as pdf_canvas

from build_frame_and_adapter import BASE, EPS, box, cyl_x, cyl_y, cyl_z, export_checked, union_all

REPO_ROOT = os.path.abspath(os.path.join(BASE, "../.."))
INTEG_JSON = os.path.join(REPO_ROOT, "docs/integration_positions.json")
GEAR_JSON = os.path.join(REPO_ROOT, "cad/gears/layout/gear_layout.json")
TMPL_DIR = os.path.join(BASE, "templates")
os.makedirs(TMPL_DIR, exist_ok=True)


def build_cleat_stl(is_wall=True):
    """Backup/study-piece PETG cleat oriented ON ITS SIDE (bevel profile in XY, length 175 mm in Z)
    per W22 COMMUNITY_VALIDATION.md so pull-out runs in the XY plane, never across Z-layers."""
    cl, ch, ct, bh = 175.0, 44.0, 7.5, 11.0
    if is_wall:
        pts = np.array([[0, 0], [ct, 0], [ct, ch - bh], [0, ch]], dtype=np.float64)
    else:
        pts = np.array([[0, bh], [ct, 0], [ct, ch], [0, ch]], dtype=np.float64)
    # Extrude along +Z (cl = 175 mm <= 180 mm A1 Mini Z): X = ct (7.5), Y = ch (44.0), Z = cl (175.0)
    bar = m3d.Manifold.extrude(m3d.CrossSection([pts]), cl)
    cuts = []
    for hz in (22.0, cl / 2.0, cl - 22.0):
        hy = 16.0 if is_wall else (ch - 16.0)
        cuts.append(cyl_x(5.4, ct + 2 * EPS, -EPS, hy, hz))
    return bar - union_all(cuts)


def build_wall_spacer_pad():
    """TPU 95A bottom-corner plumb & vibration-isolation bumper pad (7.5 mm thick for W24 8.0 mm recess)."""
    w, d, t = 32.0, 32.0, 7.5
    body = box(w, d, t)
    cut = cyl_z(4.4, t + 2 * EPS, w / 2.0, d / 2.0, -EPS) + cyl_z(8.5, 3.0 + EPS, w / 2.0, d / 2.0, t - 3.0)
    return body - cut


def build_tether_anchor():
    # Low-profile 7.7 mm height nests cleanly inside the 8.0 mm rear cleat recess!
    w, d, t, lh = 34.0, 24.0, 2.2, 5.5
    body = box(w, d, t) + box(14.0, 10.0, lh, w / 2 - 7.0, d / 2 - 5.0, t - EPS)
    cuts = [
        cyl_x(3.0, 16.0, w / 2 - 8.0, d / 2, t + lh / 2),
        cyl_z(4.4, t + 2 * EPS, 6.5, d / 2, -EPS),
        cyl_z(4.4, t + 2 * EPS, w - 6.5, d / 2, -EPS),
    ]
    return body - union_all(cuts)


def make_wall_drilling_template():
    W, H = 914.0, 260.0
    svg_path = os.path.join(TMPL_DIR, "wall_drilling_template.svg")
    pdf_path = os.path.join(TMPL_DIR, "wall_drilling_template.pdf")

    # Verified primary: Bunnings Hangman 45KG (p0390342, A$20.96); optional 457 mm (18") bar spans 450 mm AU studs.
    # Centered at X=457 mm, Y=70 mm (dead-center vertically on Fixed Upper Cleat Rail Y=12..122 mm!)
    bar_x0, bar_x1, bar_y = 457.0 - 228.5, 457.0 + 228.5, 70.0
    stud_xs = [232.0, 682.0]  # 450 mm AU standard stud spacing centred on X=457
    aux_xs = [305.0, 381.0, 457.0, 533.0, 609.0]  # 305 mm (12" p0390342) + hollow wall anchor span
    # Safety tether anchors MUST sit on Fixed Upper Cleat Rail (Y=12..122 mm), flanking the cleat!
    tether_xs = [160.0, 754.0]
    tether_y = 70.0

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
        '<rect x="0" y="0" width="914" height="260" fill="#ffffff" stroke="#111" stroke-width="0.6"/>',
        '<text x="20" y="22" font-family="Helvetica,Arial" font-size="11" font-weight="bold">HUMAN ON DISPLAY (W24) — 1:1 WALL DRILLING TEMPLATE (COMMERCIAL ALUMINIUM CLEAT)</text>',
        '<text x="20" y="36" font-family="Helvetica,Arial" font-size="7.5">PRIMARY MOUNT: Bunnings Hangman 45KG Aluminium Hanger (p0390342, A$20.96, verified) + Ramset Hollow Wall Anchors (p1160857) + MANDATORY 1.5 mm Steel Safety Tether</text>',
        # Fixed Upper Cleat Rail reference zone (Y=12..122 mm)
        '<rect x="12" y="12" width="890" height="110" fill="none" stroke="#888" stroke-dasharray="4,3" stroke-width="0.5"/>',
        '<text x="18" y="118" font-family="Helvetica,Arial" font-size="6" fill="#666">FIXED UPPER CLEAT RAIL ZONE (Y=12..122 mm) — Both cleat and safety tether anchors bolt here (NOT on removable lower hatch Y=124..598 mm)</text>',
        # 100 mm calibration bar
        '<rect x="780" y="16" width="100" height="8" fill="none" stroke="#c00" stroke-width="0.6"/>',
        '<text x="782" y="34" font-family="Helvetica,Arial" font-size="6.5" fill="#c00">100.0 mm SCALE CHECK</text>',
        # Top edge line
        '<line x1="0" y1="0" x2="914" y2="0" stroke="#000" stroke-width="1.2"/>',
        '<line x1="457" y1="0" x2="457" y2="260" stroke="#06c" stroke-dasharray="6,4" stroke-width="0.5"/>',
        # Aluminium cleat outline (305 mm verified 12" inner + 457 mm 18" stud-span outer)
        f'<rect x="{bar_x0:.1f}" y="{bar_y-16:.1f}" width="457.0" height="32.0" fill="#eef6ff" stroke="#06c" stroke-dasharray="4,2" stroke-width="0.7"/>',
        f'<rect x="{457.0-152.5:.1f}" y="{bar_y-14:.1f}" width="305.0" height="28.0" fill="#dceeff" stroke="#06c" stroke-width="0.9"/>',
        f'<text x="457" y="{bar_y-20:.1f}" text-anchor="middle" font-family="Helvetica,Arial" font-size="7" fill="#06c">HANGMAN ALUMINIUM WALL TRACK (305 mm p0390342 solid / 457 mm 18" dashed, Y=70 mm below top)</text>',
    ]
    for sx in stud_xs:
        lines.append(f'<circle cx="{sx:.1f}" cy="{bar_y:.1f}" r="5.0" fill="none" stroke="#c00" stroke-width="1.0"/>')
        lines.append(f'<line x1="{sx-9:.1f}" y1="{bar_y:.1f}" x2="{sx+9:.1f}" y2="{bar_y:.1f}" stroke="#c00" stroke-width="0.6"/>')
        lines.append(f'<line x1="{sx:.1f}" y1="{bar_y-9:.1f}" x2="{sx:.1f}" y2="{bar_y+9:.1f}" stroke="#c00" stroke-width="0.6"/>')
        lines.append(f'<text x="{sx:.1f}" y="{bar_y+26:.1f}" text-anchor="middle" font-family="Helvetica,Arial" font-size="6.5" fill="#c00">STUD 10G x 50mm (X={sx:.0f})</text>')
    for ax in aux_xs:
        lines.append(f'<circle cx="{ax:.1f}" cy="{bar_y:.1f}" r="3.0" fill="none" stroke="#06c" stroke-width="0.7"/>')
    for tx in tether_xs:
        lines.append(f'<circle cx="{tx:.1f}" cy="{tether_y:.1f}" r="4.5" fill="none" stroke="#080" stroke-width="1.0"/>')
        lines.append(f'<line x1="{tx-8:.1f}" y1="{tether_y:.1f}" x2="{tx+8:.1f}" y2="{tether_y:.1f}" stroke="#080" stroke-width="0.6"/>')
        lines.append(f'<line x1="{tx:.1f}" y1="{tether_y-8:.1f}" x2="{tx:.1f}" y2="{tether_y+8:.1f}" stroke="#080" stroke-width="0.6"/>')
        lines.append(f'<text x="{tx:.1f}" y="{tether_y+26:.1f}" text-anchor="middle" font-family="Helvetica,Arial" font-size="6.5" fill="#080">SAFETY TETHER (X={tx:.0f}, Y=70, FIXED RAIL)</text>')
    lines.append('<text x="20" y="242" font-family="Helvetica,Arial" font-size="6.8">AU STUD SPACING = 450 mm (X=232 &amp; X=682). Drive 10G x 50 mm screws into >=1 stud + Ramset Zinc Hollow Wall Anchors (p1160857) in plasterboard. ALWAYS clip steel safety tether before releasing weight.</text>')
    lines.append('</svg>')
    with open(svg_path, "w") as f:
        f.write("\n".join(lines))

    # Companion PDF
    c = pdf_canvas.Canvas(pdf_path, pagesize=(W * mm, H * mm))
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20 * mm, (H - 18) * mm, "HUMAN ON DISPLAY (W24) — 1:1 WALL DRILLING TEMPLATE (COMMERCIAL ALUMINIUM CLEAT)")
    c.setFont("Helvetica", 8)
    c.drawString(20 * mm, (H - 28) * mm, "Bunnings Hangman 45KG p0390342 (A$20.96, verified) | 450 mm AU Stud Centres: X=232 & X=682, Y=70 mm | Safety Tether on Fixed Rail: X=160 & X=754, Y=70 mm")
    c.rect(bar_x0 * mm, (H - bar_y - 16) * mm, 457 * mm, 32 * mm)
    c.rect((457.0 - 152.5) * mm, (H - bar_y - 14) * mm, 305 * mm, 28 * mm)
    for sx in stud_xs:
        c.circle(sx * mm, (H - bar_y) * mm, 4 * mm)
    for tx in tether_xs:
        c.circle(tx * mm, (H - tether_y) * mm, 4 * mm)
    c.save()
    # Keep 04_wall_mounting/ copy in sync so no stale W6 template remains
    import shutil
    wm_dir = os.path.join(BASE, "04_wall_mounting")
    shutil.copy2(svg_path, os.path.join(wm_dir, "wall_drilling_template.svg"))
    shutil.copy2(pdf_path, os.path.join(wm_dir, "wall_drilling_template.pdf"))
    print(f"Wrote {svg_path} and {pdf_path} (synced to 04_wall_mounting/)")


def make_main_board_gear_drill_template():
    """1:1 Canonical Y-down Main Board drill & cutout template (914 x 610 mm)."""
    with open(INTEG_JSON) as f:
        integ = json.load(f)
    with open(GEAR_JSON) as f:
        gears = json.load(f)

    W, H = 914.0, 610.0
    svg_path = os.path.join(TMPL_DIR, "main_board_gear_drill_template.svg")
    pdf_path = os.path.join(TMPL_DIR, "main_board_gear_drill_template.pdf")

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff" stroke="#000" stroke-width="0.8"/>',
        # Store-cut 890x586 mm Main Board outline
        '<rect x="12" y="12" width="890" height="586" fill="none" stroke="#333" stroke-width="0.8" stroke-dasharray="6,3"/>',
        '<text x="18" y="25" font-family="Helvetica,Arial" font-size="9" font-weight="bold">HUMAN ON DISPLAY (W24) — 1:1 MAIN BOARD DRILL &amp; BEARING-CARRIER TEMPLATE (CANONICAL Y-DOWN, 914x610 mm)</text>',
        '<text x="18" y="36" font-family="Helvetica,Arial" font-size="6.5">Red=Motor/608ZZ Carrier | Blue=W5 M4 Gear Shaft (use 624ZZ/M4 printed carriers) | Green=6x4 Tile Standoffs | Orange=Organ/Eye/Pipe Cutouts</text>',
    ]

    # 6x4 Tile Grid & Corner Standoffs
    tw, th = 890.0 / 6.0, 586.0 / 4.0
    for r in range(4):
        for c in range(6):
            x0, y0 = 12.0 + c * tw, 12.0 + r * th
            lines.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{tw:.2f}" height="{th:.2f}" fill="none" stroke="#ccc" stroke-width="0.35"/>')
            lines.append(f'<text x="{x0+4:.1f}" y="{y0+10:.1f}" font-family="Helvetica,Arial" font-size="5" fill="#999">r{r}_c{c}</text>')
            for bx in (x0 + 10.0, x0 + tw - 10.0):
                for by in (y0 + 10.0, y0 + th - 10.0):
                    lines.append(f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="1.7" fill="none" stroke="#0a0" stroke-width="0.45"/>')

    # Organ / Eye / Pneumatics cutouts
    for comp in integ["components"]:
        cat = comp["category"]
        if cat in ("hydraulics_rear", "electronics_rear", "cosmetic", "gear_static"):
            continue
        cid = comp["id"]
        if "canonical_bbox_xy_mm" in comp:
            x0, y0, x1, y1 = comp["canonical_bbox_xy_mm"]
            lines.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1-x0:.1f}" height="{y1-y0:.1f}" fill="#fff3e0" fill-opacity="0.4" stroke="#e65100" stroke-width="0.6"/>')
            lines.append(f'<text x="{(x0+x1)/2:.1f}" y="{y0+8:.1f}" text-anchor="middle" font-family="Helvetica,Arial" font-size="5" fill="#e65100">{cid}</text>')
        else:
            cx, cy = comp["canonical_xy_mm"]
            ew, eh, _ = comp.get("envelope_xyz_mm", [30.0, 30.0, 20.0])
            if cat == "eye":
                lines.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{max(ew,eh)/2:.1f}" fill="#fff3e0" fill-opacity="0.4" stroke="#e65100" stroke-width="0.6"/>')
            else:
                lines.append(f'<rect x="{cx-ew/2:.1f}" y="{cy-eh/2:.1f}" width="{ew:.1f}" height="{eh:.1f}" fill="#fff3e0" fill-opacity="0.4" stroke="#e65100" stroke-width="0.6"/>')
            lines.append(f'<text x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" font-family="Helvetica,Arial" font-size="5" fill="#e65100">{cid}</text>')

    # All 65 W5 Gear Shafts (converted y_canon = 610 - y_up)
    for g in gears["gears"]:
        gx = float(g["x"])
        gy = 610.0 - float(g["y"])
        bore = float(g.get("bore_dia") or g.get("bore_mm") or 4.2)
        gid = g["id"]
        is_motor = ("motor_pinion" in gid) or bool(g.get("motor_type"))
        col = "#c00" if (is_motor or bore >= 5.0) else "#06c"
        r = 6.0 if is_motor else (4.0 if bore >= 5.0 else 2.1)
        lines.append(f'<circle cx="{gx:.2f}" cy="{gy:.2f}" r="{r:.2f}" fill="none" stroke="{col}" stroke-width="0.6"/>')
        lines.append(f'<line x1="{gx-r-2:.2f}" y1="{gy:.2f}" x2="{gx+r+2:.2f}" y2="{gy:.2f}" stroke="{col}" stroke-width="0.35"/>')
        lines.append(f'<line x1="{gx:.2f}" y1="{gy-r-2:.2f}" x2="{gx:.2f}" y2="{gy+r+2:.2f}" stroke="{col}" stroke-width="0.35"/>')
        if is_motor:
            lines.append(f'<text x="{gx+8:.1f}" y="{gy+3:.1f}" font-family="Helvetica,Arial" font-size="5.5" font-weight="bold" fill="#c00">{gid} ({gx:.1f},{gy:.1f})</text>')

    # 100 mm scale bar
    lines.append('<rect x="790" y="576" width="100" height="8" fill="none" stroke="#c00" stroke-width="0.7"/>')
    lines.append('<text x="792" y="593" font-family="Helvetica,Arial" font-size="6" fill="#c00">100.0 mm SCALE CHECK</text>')
    lines.append('</svg>')
    with open(svg_path, "w") as f:
        f.write("\n".join(lines))

    # Companion PDF (full 914x610 mm poster PDF for A4 tiling in Adobe Reader / pdfposter)
    c = pdf_canvas.Canvas(pdf_path, pagesize=(W * mm, H * mm))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(18 * mm, (H - 18) * mm, "HUMAN ON DISPLAY (W24) — 1:1 MAIN BOARD GEAR SHAFT & BEARING-CARRIER DRILL TEMPLATE (65 W5 SHAFTS)")
    c.rect(12 * mm, 12 * mm, 890 * mm, 586 * mm)
    for g in gears["gears"]:
        gx = float(g["x"])
        gy_pdf = float(g["y"])  # ReportLab is Y-up, matching W5 y directly!
        r = 6.0 if "motor_pinion" in g["id"] else 2.2
        c.circle(gx * mm, gy_pdf * mm, r * mm)
    c.save()
    print(f"Wrote {svg_path} and {pdf_path} ({len(gears['gears'])} W5 shafts mapped)")


def main():
    # Remove stale W6 12 mm cleat STLs (replaced by commercial Hangman cleat + 7.5 mm side-printed backup cleats)
    for old_name in ["french_cleat_wall_section.stl", "french_cleat_piece_section.stl"]:
        p = os.path.join(BASE, "04_wall_mounting", old_name)
        if os.path.exists(p):
            os.remove(p)
            print("Removed stale W6 file:", p)

    export_checked(build_cleat_stl(is_wall=True), "04_wall_mounting/french_cleat_wall.stl")
    export_checked(build_cleat_stl(is_wall=False), "04_wall_mounting/french_cleat_board.stl")
    export_checked(build_tether_anchor(), "04_wall_mounting/safety_tether_anchor.stl")
    export_checked(build_wall_spacer_pad(), "04_wall_mounting/wall_spacer_pad.stl")
    make_wall_drilling_template()
    make_main_board_gear_drill_template()


if __name__ == "__main__":
    main()
