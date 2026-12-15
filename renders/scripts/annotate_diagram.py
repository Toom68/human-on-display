"""Booklet-ready Annotated Composition Diagram v2 & Lighting Comparison compositor (Worker W18b).

Takes the clean orthographic top-down Cycles render (_topview_base.png) and overlays
crisp numbered callout badges, leader lines, honest CAD-vs-stand-in system legend,
and scale/spec header matching docs/ART_DIRECTION.md & docs/integration_positions.json.
Also builds a 50/50 split lighting study comparison from 02_hero_front_moody.png
and 07_lighting_dark_inlets_red.png.
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
RENDERS_ROOT = REPO_ROOT / "renders"


def _load_font(size: int, bold: bool = False):
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def build_annotated_diagram():
    base_path = RENDERS_ROOT / "diagrams/_topview_base.png"
    out_path = RENDERS_ROOT / "diagrams/09_annotated_composition_diagram.png"
    if not base_path.exists():
        raise FileNotFoundError(f"Missing top-view base render: {base_path}")

    base = Image.open(base_path).convert("RGBA")

    # Canvas: 2560 x 1500 (dark gallery-booklet sheet with right-hand legend + header/footer)
    W, H = 2560, 1500
    canvas = Image.new("RGBA", (W, H), (14, 14, 17, 255))

    img_w, img_h = 1740, 1160
    img_x, img_y = 40, 115
    resized = base.resize((img_w, img_h), Image.Resampling.LANCZOS)
    canvas.paste(resized, (img_x, img_y))

    draw = ImageDraw.Draw(canvas)
    draw.rectangle(
        [img_x - 1, img_y - 1, img_x + img_w + 1, img_y + img_h + 1],
        outline=(68, 66, 72, 255),
        width=2,
    )

    f_title = _load_font(34, bold=True)
    f_sub = _load_font(18, bold=False)
    f_sec = _load_font(20, bold=True)
    f_item_b = _load_font(16, bold=True)
    f_item = _load_font(15, bold=False)
    f_badge = _load_font(16, bold=True)
    f_foot = _load_font(15, bold=False)

    draw.text(
        (40, 26),
        "HUMAN ON DISPLAY — SYSTEM COMPOSITION & CAD MAP (v2 / W26 ART DIRECTION)",
        fill=(238, 234, 226, 255),
        font=f_title,
    )
    draw.text(
        (40, 72),
        "914 x 610 mm landscape  |  ~90 mm depth  |  Real W5/W6/W7/W8/W9/W11/W15 CAD + Real Metal/Rubber (RM-1..8)  |  4-Eye W26 Default",
        fill=(165, 160, 154, 255),
        font=f_sub,
    )

    # Coordinate mapper: board mm (bx: 0..914, by: 0..610 Y-up) -> canvas pixels
    board_px_w = img_w * (914.0 / 985.0)
    board_px_h = board_px_w * (610.0 / 914.0)
    ox = img_x + (img_w - board_px_w) * 0.5
    oy = img_y + (img_h - board_px_h) * 0.5

    def b2p(bx: float, by: float) -> tuple[int, int]:
        px = ox + (bx / 914.0) * board_px_w
        py = oy + ((610.0 - by) / 610.0) * board_px_h
        return (int(round(px)), int(round(py)))

    C_ORG = (212, 78, 66, 255)      # Real CAD Organs / Flesh
    C_EYE = (84, 178, 152, 255)     # Eyes
    C_MEC = (196, 162, 92, 255)     # Gears / Cover Plates / Mechanisms
    C_FLU = (188, 62, 68, 255)      # Hydraulics / Pipe Highway
    C_THR = (158, 148, 186, 255)    # Exiled Throat / Equipment Tag

    # (num, target_board_xy_Yup, badge_offset_px, color, title, detail)
    callouts = [
        (1, (190, 370), (-115, -85), C_ORG, "[CAD+RM] Heart + Ribcage", "W8 NIH heart + W15 backplate/rail/shoe + bent 6.3mm steel ribs"),
        (2, (280, 300), (20, -76), C_MEC, "[CAD] Heartbeat Escapement", "W5 gunmetal ratchet & brass anchor (Train A); 5 orphans cut"),
        (3, (710, 170), (88, 60), C_ORG, "[CAD] Primary Lungs (x2)", "W8 NIH big & small lung masters + clamp collars (out of phase)"),
        (4, (554, 330), (0, -82), C_MEC, "[CAD+RM] Recessed Bellows / CP-2", "W9 A01-A08 bellows recessed behind CP-2 steel cutaway shroud"),
        (5, (755, 375), (-58, -74), C_THR, "[STAND-IN] Torn Trachea", "Cartilage airway severed mid-run (violence) w/ dried oxblood"),
        (6, (370, 470), (74, -52), C_EYE, "[CAD+OPT] Dominant Eye", "W7 housing buried under torn flesh collar; 24mm acrylic eye"),
        (7, (795, 280), (62, -48), C_EYE, "[CAD+RM] REV 4 Eye / CP-3", "Cloudy eye behind CP-3 Ø30 steel aperture + asymmetric shutter"),
        (8, (110, 140), (-32, -72), C_EYE, "[STAND-IN] Crossed-Out Eye", "Flesh socket w/ X-cuts & rusted wire staples; aims off-target"),
        (9, (464, 280), (-78, 48), C_EYE, "[CAD+OPT] Hidden Eye", "W7 housing tucked under CP-2 shadow lip (Trapped eye cut)"),
        (10, (300, 245), (-30, 68), C_FLU, "[CAD+RM] Pipe Highway", "Frosted supply + smoked return; W11 clamps/tees + SS jubilees"),
        (11, (715, 320), (-62, -52), C_FLU, "[CAD] Closed Artery Valve", "W11 03_valve_* turned CLOSED; upper throat branch dry"),
        (12, (855, 470), (-82, -44), C_THR, "[CAD+RM] Throat & Voice Rig", "Plated throat; W9 B02-B04 direct on CP-3; real rubber belt slack"),
        (13, (254, 232), (-68, 66), C_ORG, "[CAD] Swallowing Flesh (F1-F4)", "W8 F4 drape swallowing pipe highway; amber serous at seams"),
        (14, (118, 248), (-55, -70), C_MEC, "[RM-6] CP-1 Inspection Plate", "Oxidised sheet steel w/ Ø55 cutout & blackened socket bolts"),
        (15, (735, 62), (0, -56), C_MEC, "[RM-3/CAD] Chain & Cam-Tapper", "Real oiled steel chain run + W5 cam-tapper tapping F2 flesh"),
        (16, (846, 404), (-110, -28), C_THR, "[RM-8] STOP TALKING Tag", "72x20mm tarnished equipment tag near throat + 4 clinical marks"),
    ]

    for num, bxy, off, col, _, _ in callouts:
        tx, ty = b2p(*bxy)
        bx_p = max(img_x + 24, min(img_x + img_w - 24, tx + off[0]))
        by_p = max(img_y + 24, min(img_y + img_h - 24, ty + off[1]))

        draw.line([(tx, ty), (bx_p, by_p)], fill=(8, 8, 10, 235), width=5)
        draw.line([(tx, ty), (bx_p, by_p)], fill=col, width=2)
        draw.ellipse([tx - 5, ty - 5, tx + 5, ty + 5], fill=col, outline=(10, 10, 12, 255), width=2)

        r = 15
        draw.ellipse([bx_p - r, by_p - r, bx_p + r, by_p + r], fill=(16, 16, 20, 245), outline=col, width=3)
        label = str(num)
        bbox = draw.textbbox((0, 0), label, font=f_badge)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((bx_p - tw * 0.5, by_p - th * 0.5 - 2), label, fill=(245, 242, 236, 255), font=f_badge)

    # Right-hand legend panel
    lx = img_x + img_w + 34
    ly = img_y
    draw.rectangle([lx - 14, ly, W - 34, img_y + img_h], fill=(20, 20, 24, 255), outline=(58, 56, 62, 255), width=1)
    draw.text((lx + 4, ly + 14), "SYSTEM LEGEND  ([CAD] = Real STL, [RM] = Real Metal/Rubber)", fill=(235, 230, 220, 255), font=f_sec)
    draw.line([(lx + 4, ly + 44), (W - 52, ly + 44)], fill=(65, 62, 68, 255), width=1)

    cur_y = ly + 56
    for num, _, _, col, title, detail in callouts:
        r = 12
        cx, cy = lx + 16, cur_y + 15
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(16, 16, 20, 255), outline=col, width=2)
        lbl = str(num)
        bb = draw.textbbox((0, 0), lbl, font=f_item_b)
        draw.text((cx - (bb[2] - bb[0]) * 0.5, cy - (bb[3] - bb[1]) * 0.5 - 2), lbl, fill=(242, 238, 232, 255), font=f_item_b)
        draw.text((lx + 36, cur_y + 1), title, fill=(235, 230, 222, 255), font=f_item_b)
        draw.text((lx + 36, cur_y + 22), detail, fill=(158, 154, 148, 255), font=f_item)
        cur_y += 67

    # Footer / Honesty note derived directly from renders/cad_audit.json
    draw.text(
        (40, H - 175),
        "DEPENDENCY CHAIN (LEFT -> RIGHT):  Heart (1) -> Escapement (2) -> 3-Plane Gunmetal Gear Field -> Recessed Bellows (4) -> Out-of-Phase Lungs (3).",
        fill=(206, 200, 190, 255),
        font=f_sub,
    )
    draw.text(
        (40, H - 142),
        "SILENCED TWICE:  Air cut violently (Torn Trachea, 5); Blood cut administratively (W11 Valve CLOSED, 11); Voice belt slipped slack (12); Tag (16).",
        fill=(180, 174, 166, 255),
        font=f_sub,
    )
    draw.text(
        (40, H - 108),
        "W26 SUBTRACTION:  5 corner orphan gears removed; Trapped eye cut (4-eye default); Blood cut ~65% to 3 focal zones + amber serous; 4 clinical marks only.",
        fill=(165, 160, 154, 255),
        font=f_sub,
    )

    audit_path = RENDERS_ROOT / "cad_audit.json"
    cad_count = 0
    standin_count = 0
    if audit_path.exists():
        audit = json.loads(audit_path.read_text())
        cad_count = len(audit.get("real_cad_loaded", []))
        standin_count = len(audit.get("procedural_standins", []))
    honesty_line1 = (
        f"CAD HONESTY AUDIT ({cad_count} real CAD STL groups, {standin_count} stand-in/real-material groups — see renders/cad_audit.json): "
        "REAL CAD = W5 gears/mechs, W6 plates, W7 eye housings, W8 heart/lungs/collars/flesh F1-F4,"
    )
    honesty_line2 = (
        "W9 bellows/voice rig, W11 clamps/tees/pulse/valve, W15 ribcage hardware.   "
        "STAND-INS / REAL MATERIALS = RM-1..8 bent steel ribs, cover plates, rubber belt, steel chain, optics, airway & shadow-box frame."
    )
    draw.text((40, H - 72), honesty_line1, fill=(142, 138, 134, 255), font=f_foot)
    draw.text((40, H - 46), honesty_line2, fill=(142, 138, 134, 255), font=f_foot)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, quality=95)
    print(f"[W18b] Saved annotated composition diagram v2 -> {out_path} ({W}x{H})")


def build_lighting_comparison():
    p_std = RENDERS_ROOT / "hero/02_hero_front_moody.png"
    p_red = RENDERS_ROOT / "lighting_study/07_lighting_dark_inlets_red.png"
    out_path = RENDERS_ROOT / "lighting_study/08_lighting_comparison_split.png"
    if not (p_std.exists() and p_red.exists()):
        print("[W18b] Skipping comparison split (missing inputs)")
        return

    im_std = Image.open(p_std).convert("RGB")
    im_red = Image.open(p_red).convert("RGB")
    W, H = im_std.size
    if im_red.size != (W, H):
        im_red = im_red.resize((W, H), Image.Resampling.LANCZOS)

    comp = Image.new("RGB", (W, H + 76), (14, 14, 17))
    half = W // 2
    comp.paste(im_std.crop((0, 0, half, H)), (0, 76))
    comp.paste(im_red.crop((half, 0, W, H)), (half, 76))

    draw = ImageDraw.Draw(comp)
    draw.line([(half, 76), (half, H + 76)], fill=(210, 62, 52), width=3)

    f_hdr = _load_font(23, bold=True)
    f_sub = _load_font(15, bold=False)
    draw.text((28, 16), "STANDARD GALLERY WARM-COOL TRACK SPOTLIGHT", fill=(230, 224, 214), font=f_hdr)
    draw.text((28, 48), "2900K raking warm key + cool slate ambient fill + grazing steel rim", fill=(155, 150, 145), font=f_sub)
    draw.text((half + 28, 16), "OPTIONAL DIM-RED DARK-INLET STUDY", fill=(235, 92, 78), font=f_hdr)
    draw.text((half + 28, 48), "Dim evening room + 3 crimson cavity LEDs (hidden eye, throat, top-center)", fill=(175, 140, 136), font=f_sub)

    comp.save(out_path, quality=95)
    print(f"[W18b] Saved lighting comparison split -> {out_path} ({W}x{H+76})")


if __name__ == "__main__":
    build_annotated_diagram()
    build_lighting_comparison()
