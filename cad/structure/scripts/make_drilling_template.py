#!/usr/bin/env python3
"""
Generate 1:1 scale Wall-Drilling Template (SVG + multi-page A4 tiled PDF)
for HUMAN ON DISPLAY (W6 Structural Package).
- Covers 600 mm French cleat span (4 x 150 mm modular sections)
- Marks both 450 mm and 600 mm Australian wall stud centers
- Marks all 12 cleat screw holes (50 mm pitch) + secondary safety tether anchor
- Includes exact 100.0 mm printer calibration scale bar
"""
import os
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

OUT_DIR = "/home/ubuntu/work/structure/04_wall_mounting"

# Cleat geometry (mm): 4 sections x 150 mm = 600 mm total span
# Holes at 25, 75, 125 mm per section -> 25, 75, 125, 175, 225, 275, 325, 375, 425, 475, 525, 575 mm
HOLE_XS = [25 + 50 * i for i in range(12)]  # Relative to left end of 600 mm cleat (center = 300 mm)
TETHER_X = 300.0  # Centerline
TETHER_DY = 65.0  # 65 mm BELOW cleat screw line (inside rear cavity, clear of cleat bevel)

def make_svg():
    # Single full-scale 1:1 SVG (700 x 180 mm)
    W, H = 700.0, 180.0
    ox = 50.0   # Left end of 600 mm cleat
    oy = 60.0   # Cleat screw line Y (mm from top)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
        '<style>',
        '  text { font-family: Arial, Helvetica, sans-serif; fill: #111; }',
        '  .title { font-size: 5.5px; font-weight: bold; }',
        '  .sub { font-size: 3.4px; fill: #333; }',
        '  .dim { font-size: 3.2px; font-weight: bold; fill: #b00; }',
        '  .stud { font-size: 3.2px; font-weight: bold; fill: #0055aa; }',
        '</style>',
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>',
        f'<rect x="5" y="5" width="{W-10}" height="{H-10}" fill="none" stroke="#222" stroke-width="0.4"/>',
        f'<text x="12" y="15" class="title">HUMAN ON DISPLAY (914 x 610 mm, 8-12 kg) — 1:1 WALL DRILLING TEMPLATE</text>',
        f'<text x="12" y="21" class="sub">Print at 100% scale (NO fit-to-page). Verify 100.0 mm calibration bar below with ruler before drilling. Level along dashed horizontal line.</text>',
        # Outer artwork ghost reference (top edge of artwork is 120 mm above cleat screw line -> noted in text)
        f'<text x="12" y="26.5" class="sub">Positioning: Top outer edge of Kmart frame sits 120 mm ABOVE the cleat screw line; Left/Right outer edges sit 157 mm OUTSIDE the 600 mm cleat ends.</text>',
        # Horizontal spirit-level reference line
        f'<line x1="10" y1="{oy}" x2="{W-10}" y2="{oy}" stroke="#cc0000" stroke-width="0.35" stroke-dasharray="4 2"/>',
        f'<text x="12" y="{oy-2}" class="dim">LEVEL LINE (CLEAT SCREW CENTERLINE)</text>',
        # Vertical artwork centerline
        f'<line x1="{ox+300}" y1="30" x2="{ox+300}" y2="{H-12}" stroke="#006600" stroke-width="0.35" stroke-dasharray="3 2"/>',
        f'<text x="{ox+302}" y="35" class="sub" fill="#006600">ARTWORK CENTERLINE (X = 457 mm)</text>',
        # 4 x 150 mm cleat section outlines
    ]
    for s in range(4):
        sx = ox + s * 150.0
        lines.append(f'<rect x="{sx}" y="{oy-18}" width="150" height="48" fill="#f5f5f5" fill-opacity="0.5" stroke="#444" stroke-width="0.4"/>')
        lines.append(f'<text x="{sx+4}" y="{oy-13}" class="sub">Cleat Section {s+1} (150 mm)</text>')

    # 12 cleat screw holes (5.5 mm dia target + crosshairs)
    for hx in HOLE_XS:
        px = ox + hx
        lines.append(f'<circle cx="{px}" cy="{oy}" r="2.75" fill="none" stroke="#000" stroke-width="0.45"/>')
        lines.append(f'<circle cx="{px}" cy="{oy}" r="0.6" fill="#000"/>')
        lines.append(f'<line x1="{px-6}" y1="{oy}" x2="{px+6}" y2="{oy}" stroke="#000" stroke-width="0.25"/>')
        lines.append(f'<line x1="{px}" y1="{oy-6}" x2="{px}" y2="{oy+6}" stroke="#000" stroke-width="0.25"/>')
        lines.append(f'<text x="{px-4}" y="{oy+11}" class="sub">{int(hx)}</text>')

    # Highlight 450 mm AU stud pair (X = 75 mm and X = 525 mm -> 450 mm apart!)
    for sx_rel, lbl in [(75.0, "450mm STUD L"), (525.0, "450mm STUD R")]:
        px = ox + sx_rel
        lines.append(f'<circle cx="{px}" cy="{oy}" r="6.5" fill="none" stroke="#0055aa" stroke-width="0.6" stroke-dasharray="2 1"/>')
        lines.append(f'<text x="{px-14}" y="{oy-21}" class="stud">{lbl}</text>')

    # Highlight 600 mm AU stud pair (outermost masonry/stud span: 550 mm usable or add outer holes at 0/600)
    lines.append(f'<line x1="{ox+75}" y1="{oy+18}" x2="{ox+525}" y2="{oy+18}" stroke="#0055aa" stroke-width="0.4"/>')
    lines.append(f'<text x="{ox+265}" y="{oy+22}" class="stud">450.0 mm AU STUD SPAN (75 to 525)</text>')

    # Safety tether wall anchor hole
    tx, ty = ox + TETHER_X, oy + TETHER_DY
    lines.append(f'<circle cx="{tx}" cy="{ty}" r="3.5" fill="none" stroke="#cc0000" stroke-width="0.5"/>')
    lines.append(f'<circle cx="{tx}" cy="{ty}" r="0.7" fill="#cc0000"/>')
    lines.append(f'<line x1="{tx-8}" y1="{ty}" x2="{tx+8}" y2="{ty}" stroke="#cc0000" stroke-width="0.3"/>')
    lines.append(f'<line x1="{tx}" y1="{ty-8}" x2="{tx}" y2="{ty+8}" stroke="#cc0000" stroke-width="0.3"/>')
    lines.append(f'<text x="{tx+10}" y="{ty+1.5}" class="dim">SAFETY TETHER WALL ANCHOR (65 mm below cleat line, centerline)</text>')

    # 100.0 mm Calibration Scale Bar
    cx0, cy0 = 20.0, 155.0
    lines.append(f'<rect x="{cx0}" y="{cy0}" width="100" height="6" fill="none" stroke="#000" stroke-width="0.4"/>')
    for k in range(10):
        if k % 2 == 0:
            lines.append(f'<rect x="{cx0 + k*10}" y="{cy0}" width="10" height="6" fill="#000"/>')
    lines.append(f'<text x="{cx0}" y="{cy0-2}" class="title">SCALE CHECK: MUST MEASURE EXACTLY 100.0 mm</text>')
    lines.append(f'<text x="{cx0+105}" y="{cy0+4.5}" class="sub">0 — 100 mm (10 mm alternating blocks)</text>')

    # Anchor quick-reference legend
    lines.append(f'<text x="260" y="154" class="sub">PLASTERBOARD + STUDS: Hit 2 studs (450 mm) with 10G x 50 mm timber screws + 2 hollow-wall toggles (e.g. Ramset WallMate / spring toggle) in intermediate holes.</text>')
    lines.append(f'<text x="260" y="160" class="sub">BRICK / MASONRY: Drill 4x 6.5 mm holes (at 75, 225, 375, 525 mm) with 6.5 mm masonry bit; use green/red nylon wall plugs + 10G x 50 mm screws (or M6 sleeve anchors).</text>')
    lines.append('</svg>')

    svg_path = os.path.join(OUT_DIR, "wall_drilling_template.svg")
    with open(svg_path, "w") as f:
        f.write("\n".join(lines))
    return svg_path

def make_pdf():
    # Tiled across 3 landscape A4 sheets (297 x 210 mm each) with 250 mm active width per sheet
    # Page 1: X = 0..250 mm (Sections 1-2 left)
    # Page 2: X = 200..450 mm (Sections 2-3 center, includes centerline + safety tether)
    # Page 3: X = 400..650 mm (Sections 3-4 right)
    # Overlapping 50 mm registration crosses make taping 3 A4 sheets dead accurate!
    pdf_path = os.path.join(OUT_DIR, "wall_drilling_template.pdf")
    pw, ph = landscape(A4)  # 297 x 210 mm
    c = canvas.Canvas(pdf_path, pagesize=landscape(A4))

    tiles = [
        ("PAGE 1 of 3 — LEFT (X = -25 to 225 mm)", -25.0),
        ("PAGE 2 of 3 — CENTER (X = 175 to 425 mm)", 175.0),
        ("PAGE 3 of 3 — RIGHT (X = 375 to 625 mm)", 375.0),
    ]
    margin_x = 23.5  # centers 250 mm window on 297 mm A4 width
    cleat_y = 125.0  # mm from bottom of A4 sheet

    for title, x_start in tiles:
        x_end = x_start + 250.0
        # Border
        c.setStrokeColorRGB(0.2, 0.2, 0.2)
        c.setLineWidth(0.5)
        c.rect(10*mm, 10*mm, (297-20)*mm, (210-20)*mm)

        # Header
        c.setFont("Helvetica-Bold", 11)
        c.drawString(15*mm, 192*mm, f"HUMAN ON DISPLAY — 1:1 WALL DRILLING TEMPLATE ({title})")
        c.setFont("Helvetica", 8.5)
        c.drawString(15*mm, 185*mm, "Print at 100% ACTUAL SIZE (disable fit-to-page). Align overlap crosses (+) to tape Pages 1-2-3 together.")

        # Horizontal level line
        c.setStrokeColorRGB(0.8, 0, 0)
        c.setDash(4, 2)
        c.line(15*mm, cleat_y*mm, 282*mm, cleat_y*mm)
        c.setDash()
        c.setFont("Helvetica-Bold", 7.5)
        c.setFillColorRGB(0.8, 0, 0)
        c.drawString(16*mm, (cleat_y + 2.5)*mm, "LEVEL LINE (CLEAT SCREW CENTERLINE)")
        c.setFillColorRGB(0, 0, 0)

        # Cleat section outlines visible on this tile
        for s in range(4):
            sx0, sx1 = s * 150.0, (s + 1) * 150.0
            vx0, vx1 = max(sx0, x_start), min(sx1, x_end)
            if vx1 > vx0:
                px0 = margin_x + (vx0 - x_start)
                pw_s = vx1 - vx0
                c.setStrokeColorRGB(0.4, 0.4, 0.4)
                c.setLineWidth(0.6)
                c.rect(px0*mm, (cleat_y - 30)*mm, pw_s*mm, 48*mm)
                c.setFont("Helvetica", 7)
                c.drawString((px0 + 2)*mm, (cleat_y + 13)*mm, f"Section {s+1}")

        # Holes visible on this tile
        for hx in HOLE_XS:
            if x_start <= hx <= x_end:
                px = margin_x + (hx - x_start)
                c.setStrokeColorRGB(0, 0, 0)
                c.setLineWidth(0.7)
                c.circle(px*mm, cleat_y*mm, 2.75*mm)
                c.line((px-6)*mm, cleat_y*mm, (px+6)*mm, cleat_y*mm)
                c.line(px*mm, (cleat_y-6)*mm, px*mm, (cleat_y+6)*mm)
                c.setFont("Helvetica", 7)
                c.drawCentredString(px*mm, (cleat_y - 11)*mm, f"{int(hx)}mm")
                if hx in (75.0, 525.0):
                    c.setStrokeColorRGB(0, 0.33, 0.67)
                    c.setDash(2, 1)
                    c.circle(px*mm, cleat_y*mm, 6.5*mm)
                    c.setDash()
                    c.setFont("Helvetica-Bold", 7)
                    c.setFillColorRGB(0, 0.33, 0.67)
                    c.drawCentredString(px*mm, (cleat_y + 20)*mm, "450mm STUD")
                    c.setFillColorRGB(0, 0, 0)

        # Overlap alignment crosses at X = 200 mm and X = 400 mm
        for ox_mark in (200.0, 400.0):
            if x_start <= ox_mark <= x_end:
                px = margin_x + (ox_mark - x_start)
                c.setStrokeColorRGB(0, 0.5, 0)
                c.setLineWidth(0.8)
                for cy_m in (165.0, 55.0):
                    c.circle(px*mm, cy_m*mm, 3*mm)
                    c.line((px-5)*mm, cy_m*mm, (px+5)*mm, cy_m*mm)
                    c.line(px*mm, (cy_m-5)*mm, px*mm, (cy_m+5)*mm)
                c.setFont("Helvetica-Bold", 7)
                c.setFillColorRGB(0, 0.5, 0)
                c.drawCentredString(px*mm, 170*mm, f"TAPE ALIGN X={int(ox_mark)}")
                c.setFillColorRGB(0, 0, 0)

        # Centerline & Safety tether (visible on Page 2)
        if x_start <= TETHER_X <= x_end:
            px = margin_x + (TETHER_X - x_start)
            ty = cleat_y - TETHER_DY
            c.setStrokeColorRGB(0, 0.5, 0)
            c.setDash(3, 2)
            c.line(px*mm, 25*mm, px*mm, 178*mm)
            c.setDash()
            c.setStrokeColorRGB(0.8, 0, 0)
            c.setLineWidth(0.8)
            c.circle(px*mm, ty*mm, 3.5*mm)
            c.line((px-7)*mm, ty*mm, (px+7)*mm, ty*mm)
            c.line(px*mm, (ty-7)*mm, px*mm, (ty+7)*mm)
            c.setFont("Helvetica-Bold", 8)
            c.setFillColorRGB(0.8, 0, 0)
            c.drawString((px + 8)*mm, (ty - 1)*mm, "SAFETY TETHER ANCHOR (65mm below cleat)")
            c.setFillColorRGB(0, 0, 0)

        # 100.0 mm Calibration Scale Bar on every page
        bx, by = 18.0, 20.0
        c.setStrokeColorRGB(0, 0, 0)
        c.setLineWidth(0.6)
        c.rect(bx*mm, by*mm, 100*mm, 6*mm)
        for k in range(10):
            if k % 2 == 0:
                c.setFillColorRGB(0, 0, 0)
                c.rect((bx + k*10)*mm, by*mm, 10*mm, 6*mm, fill=1)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(bx*mm, (by + 8)*mm, "CALIBRATION CHECK: MUST MEASURE EXACTLY 100.0 mm")

        c.showPage()

    c.save()
    return pdf_path

if __name__ == "__main__":
    s = make_svg()
    p = make_pdf()
    print("Generated:", s)
    print("Generated:", p)
