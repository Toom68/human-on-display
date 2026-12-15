"""Booklet-ready Annotated Composition Diagram & Lighting Comparison compositor (Worker W18).

Takes the clean orthographic top-down Cycles render (_topview_base.png) and overlays
crisp numbered callout badges, leader lines, system legend, and scale/spec header.
Also builds a side-by-side / split lighting study comparison from 02_hero_front_moody.png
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
    bw, bh = base.size  # 1920 x 1280

    # Canvas: 2480 x 1460 (clean dark gallery-booklet sheet with right-hand legend + header/footer)
    W, H = 2480, 1460
    canvas = Image.new("RGBA", (W, H), (16, 16, 19, 255))

    # Place base render at left (x=40, y=110), scaled to fit 1740 x 1160
    img_w, img_h = 1740, 1160
    img_x, img_y = 40, 115
    resized = base.resize((img_w, img_h), Image.Resampling.LANCZOS)
    canvas.paste(resized, (img_x, img_y))

    draw = ImageDraw.Draw(canvas)

    # Subtle border around render
    draw.rectangle(
        [img_x - 1, img_y - 1, img_x + img_w + 1, img_y + img_h + 1],
        outline=(70, 68, 74, 255),
        width=2,
    )

    f_title = _load_font(34, bold=True)
    f_sub = _load_font(18, bold=False)
    f_sec = _load_font(20, bold=True)
    f_item_b = _load_font(17, bold=True)
    f_item = _load_font(16, bold=False)
    f_badge = _load_font(17, bold=True)
    f_foot = _load_font(15, bold=False)

    # Header bar
    draw.text((40, 28), "HUMAN ON DISPLAY — SYSTEM COMPOSITION & SUBSYSTEM MAP", fill=(238, 234, 226, 255), font=f_title)
    draw.text(
        (40, 72),
        "914 x 610 mm landscape face  |  ~90 mm wall depth  |  65 verified W5 CAD gears (3 planes) + procedural organ/pipe stand-ins",
        fill=(165, 160, 154, 255),
        font=f_sub,
    )

    # Coordinate mapper: board mm (bx: 0..914, by: 0..610 Y-up) -> canvas pixels
    # Ortho camera has ortho_scale=0.985m across 1920px => board 0.914m spans 914/985 of width centered
    board_px_w = img_w * (914.0 / 985.0)
    board_px_h = board_px_w * (610.0 / 914.0)
    ox = img_x + (img_w - board_px_w) * 0.5
    oy = img_y + (img_h - board_px_h) * 0.5

    def b2p(bx: float, by: float) -> tuple[int, int]:
        px = ox + (bx / 914.0) * board_px_w
        py = oy + ((610.0 - by) / 610.0) * board_px_h
        return (int(round(px)), int(round(py)))

    # Callouts: (num, target_board_xy, badge_offset_px, category_color, title, detail)
    C_ORG = (210, 72, 62, 255)      # Organs / Flesh
    C_EYE = (88, 178, 152, 255)     # Eyes
    C_MEC = (212, 168, 86, 255)     # Mechanisms / Gears
    C_FLU = (196, 54, 58, 255)      # Circulation / Pipe Highway
    C_THR = (158, 148, 186, 255)    # Silenced Throat / Plaque

    callouts = [
        (1, (190, 370), (-110, -85), C_ORG, "Heart + Half-Built Ribcage", "Silicone half-relief; 4 steel ribs clear flesh; V1 strut"),
        (2, (280, 300), (20, -75), C_MEC, "Heartbeat Escapement", "W5 CAD ratchet ticked per beat (Train A)"),
        (3, (710, 170), (95, 65), C_ORG, "Primary Lungs (Big + Small)", "Out-of-phase silicone lungs; primary fear display"),
        (4, (475, 315), (0, -78), C_MEC, "Exposed Bellows + Crank", "Machine replacement diaphragm driving lungs"),
        (5, (755, 382), (-55, -72), C_THR, "Violently Torn Trachea", "Ribbed airway severed mid-run (violence)"),
        (6, (370, 470), (75, -55), C_EYE, "Dominant Eye (Newest)", "W7 housing, eyelids, precise tracking, no REV"),
        (7, (795, 330), (62, -40), C_EYE, "REV 4 Eye + Occluder", "Cloudy laggy eye behind W5 5-tooth occluding gear"),
        (8, (110, 140), (-40, -68), C_EYE, "Crossed-Out Eye", "X-cuts + rusted staples; tracks slightly off-target"),
        (9, (505, 360), (52, -62), C_EYE, "Trapped Eye", "Pan-only inside W5 z32 ring gear"),
        (10, (440, 280), (-72, 48), C_EYE, "Hidden Eye (Dark Inlet)", "Recessed cavity; peeks out only when alone"),
        (11, (300, 245), (-35, 65), C_FLU, "Pipe Highway + Splices", "Clear rigid supply/return mains + barb/jubilee vessels"),
        (12, (770, 310), (-65, -48), C_FLU, "Closed Artery Valve", "W9 valve wheel turned CLOSED (paperwork)"),
        (13, (855, 470), (-82, -55), C_THR, "Exiled Throat + Voice Rig", "Plated-shut larynx; W9 voice belt slipped off pulley"),
        (14, (255, 215), (-55, 70), C_MEC, "Flesh-Jammed Dead Gears", "W5 broken-tooth static gears choked with wet flesh/blood"),
        (15, (625, 165), (-85, 72), C_MEC, "Little Mechanisms", "Cam-tapper on flesh, vertical worm, chain run"),
        (16, (678, 29), (-115, -35), C_THR, "STOP TALKING Plaque", "Engraved brushed silver plate; bottom right-center"),
    ]

    # Draw leader lines & numbered badges
    for num, bxy, off, col, _, _ in callouts:
        tx, ty = b2p(*bxy)
        bx_p = max(img_x + 24, min(img_x + img_w - 24, tx + off[0]))
        by_p = max(img_y + 24, min(img_y + img_h - 24, ty + off[1]))

        # Dark halo + colored leader line
        draw.line([(tx, ty), (bx_p, by_p)], fill=(10, 10, 12, 230), width=5)
        draw.line([(tx, ty), (bx_p, by_p)], fill=col, width=2)
        # Target dot
        draw.ellipse([tx - 5, ty - 5, tx + 5, ty + 5], fill=col, outline=(12, 12, 14, 255), width=2)
        # Numbered circle badge
        r = 16
        draw.ellipse([bx_p - r, by_p - r, bx_p + r, by_p + r], fill=(18, 18, 22, 245), outline=col, width=3)
        label = str(num)
        bbox = draw.textbbox((0, 0), label, font=f_badge)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((bx_p - tw * 0.5, by_p - th * 0.5 - 2), label, fill=(245, 242, 236, 255), font=f_badge)

    # Right-hand legend panel
    lx = img_x + img_w + 36
    ly = img_y
    draw.rectangle([lx - 14, ly, W - 36, img_y + img_h], fill=(22, 22, 26, 255), outline=(58, 56, 62, 255), width=1)
    draw.text((lx + 4, ly + 14), "SYSTEM LEGEND", fill=(235, 230, 220, 255), font=f_sec)
    draw.line([(lx + 4, ly + 44), (W - 56, ly + 44)], fill=(65, 62, 68, 255), width=1)

    cur_y = ly + 58
    for num, _, _, col, title, detail in callouts:
        r = 13
        cx, cy = lx + 18, cur_y + 16
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(18, 18, 22, 255), outline=col, width=2)
        lbl = str(num)
        bb = draw.textbbox((0, 0), lbl, font=f_item_b)
        draw.text((cx - (bb[2] - bb[0]) * 0.5, cy - (bb[3] - bb[1]) * 0.5 - 2), lbl, fill=(242, 238, 232, 255), font=f_item_b)
        draw.text((lx + 40, cur_y + 2), title, fill=(235, 230, 222, 255), font=f_item_b)
        draw.text((lx + 40, cur_y + 24), detail, fill=(158, 154, 148, 255), font=f_item)
        cur_y += 66

    # Footer / Honesty note
    draw.text(
        (40, H - 145),
        "DEPENDENCY CHAIN (LEFT -> RIGHT):  Heart beats -> ticks Escapement (2) -> drives 3-plane Gear Field -> pumps Bellows (4) -> breathes Lungs (3).",
        fill=(206, 200, 190, 255),
        font=f_sub,
    )
    draw.text(
        (40, H - 115),
        "SILENCED TWICE:  Trachea torn violently mid-run (5); Throat artery valve closed administratively (12); Voice machine drive belt slipped off pulley (13).",
        fill=(180, 174, 166, 255),
        font=f_sub,
    )
    # Derive CAD honesty footer from renders/cad_audit.json so unmerged sibling CAD is never credited when absent
    cad_parts: list[str] = []
    audit_path = RENDERS_ROOT / "cad_audit.json"
    if audit_path.exists():
        audit = json.loads(audit_path.read_text())
        labels = [entry.get("label", "") for entry in audit.get("real_cad_loaded", [])]
        if any("W5" in lb for lb in labels):
            cad_parts.append("65 W5 gears + mechanisms")
        if any("Structure plate" in lb for lb in labels):
            cad_parts.append("W6 layer plates")
        if any("W7" in lb for lb in labels):
            cad_parts.append("W7 dominant/trapped housings")
        if any("W9" in lb for lb in labels):
            cad_parts.append("W9 voice rig & valve")
    if cad_parts:
        honesty_text = (
            "CAD HONESTY NOTE:  Real CAD STLs rendered for "
            + ", ".join(cad_parts)
            + ".  Procedural stand-ins for remaining organs, ribcage, pipes, flesh, blood & frame."
        )
    else:
        honesty_text = (
            "CAD HONESTY NOTE:  No CAD audit found; see renders/cad_audit.json after running render_all.py."
        )
    draw.text(
        (40, H - 72),
        honesty_text,
        fill=(136, 132, 128, 255),
        font=f_foot,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, quality=95)
    print(f"[W18] Saved annotated composition diagram -> {out_path} ({W}x{H})")


def build_lighting_comparison():
    p_std = RENDERS_ROOT / "hero/02_hero_front_moody.png"
    p_red = RENDERS_ROOT / "lighting_study/07_lighting_dark_inlets_red.png"
    out_path = RENDERS_ROOT / "lighting_study/08_lighting_comparison_split.png"
    if not (p_std.exists() and p_red.exists()):
        print("[W18] Skipping comparison split (missing inputs)")
        return

    im_std = Image.open(p_std).convert("RGB")
    im_red = Image.open(p_red).convert("RGB")
    W, H = im_std.size
    if im_red.size != (W, H):
        im_red = im_red.resize((W, H), Image.Resampling.LANCZOS)

    # Create diagonal/vertical 50-50 split comparison + header labels
    comp = Image.new("RGB", (W, H + 76), (14, 14, 17))
    half = W // 2
    comp.paste(im_std.crop((0, 0, half, H)), (0, 76))
    comp.paste(im_red.crop((half, 0, W, H)), (half, 76))

    draw = ImageDraw.Draw(comp)
    draw.line([(half, 76), (half, H + 76)], fill=(220, 68, 56), width=3)

    f_hdr = _load_font(24, bold=True)
    f_sub = _load_font(16, bold=False)
    draw.text((28, 16), "STANDARD GALLERY TRACK SPOTLIGHT", fill=(230, 224, 214), font=f_hdr)
    draw.text((28, 48), "Warm halogen raking key + dark charcoal wall", fill=(155, 150, 145), font=f_sub)
    draw.text((half + 28, 16), "INTERNAL DIM-RED DARK-INLET LIGHTING STUDY", fill=(235, 92, 78), font=f_hdr)
    draw.text((half + 28, 48), "Low evening ambient + 4 crimson cavity LEDs (hidden eye, throat, top, bottom-left)", fill=(175, 140, 136), font=f_sub)

    comp.save(out_path, quality=95)
    print(f"[W18] Saved lighting comparison split -> {out_path} ({W}x{H+76})")


if __name__ == "__main__":
    build_annotated_diagram()
    build_lighting_comparison()
