#!/usr/bin/env python3
"""Reproducible Python PDF pipeline for HUMAN ON DISPLAY Assembly Booklet.

Generates:
  - booklet/diagrams/*.svg (via generate_diagrams.py)
  - booklet/_imgcache/*.jpg (print-sharp resized copies of repo renders/CAD sheets)
  - booklet/assembly-booklet.html (intermediate source for inspection)
  - booklet/assembly-booklet.pdf (final A4 printable beginner build manual)

Usage:
  python3 booklet/build_booklet.py
"""

from pathlib import Path
import sys

from PIL import Image
from pypdf import PdfReader
import weasyprint

BOOKLET_DIR = Path(__file__).resolve().parent
REPO_ROOT = BOOKLET_DIR.parent
CACHE_DIR = BOOKLET_DIR / "_imgcache"
DIAG_DIR = BOOKLET_DIR / "diagrams"
OUT_HTML = BOOKLET_DIR / "assembly-booklet.html"
OUT_PDF = BOOKLET_DIR / "assembly-booklet.pdf"

sys.path.insert(0, str(BOOKLET_DIR))

import generate_diagrams  # noqa: E402
from styles import CSS  # noqa: E402
from chapters_a import build_chapters_0_to_6  # noqa: E402
from chapters_b import build_chapters_7_to_appendix  # noqa: E402


def prepare_image(rel_path: str, max_px: int = 1500) -> str:
    """Flatten/resize repo PNGs to crisp 150-200 DPI print JPEGs on white bg."""
    src = REPO_ROOT / rel_path
    if not src.exists():
        raise FileNotFoundError(f"Missing required booklet image asset: {src}")

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = rel_path.replace("/", "__").rsplit(".", 1)[0] + ".jpg"
    dst = CACHE_DIR / safe_name

    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        with Image.open(src) as im:
            im.load()
            if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
                bg = Image.new("RGB", im.size, (255, 255, 255))
                rgba = im.convert("RGBA")
                bg.paste(rgba, mask=rgba.split()[3])
                rgb = bg
            else:
                rgb = im.convert("RGB")
            if max(rgb.size) > max_px:
                rgb.thumbnail((max_px, max_px), Image.Resampling.LANCZOS)
            rgb.save(dst, "JPEG", quality=88, optimize=True)

    return dst.as_uri()


def get_svg(filename: str) -> str:
    path = DIAG_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing generated SVG diagram: {path}")
    return path.as_uri()


def build_html() -> str:
    body = (
        build_chapters_0_to_6(prepare_image, get_svg)
        + build_chapters_7_to_appendix(prepare_image, get_svg, REPO_ROOT)
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <title>HUMAN ON DISPLAY — Beginner Assembly Booklet</title>
  <style>{CSS}</style>
</head>
<body>
{body}
</body>
</html>
"""


def main() -> None:
    # 1. Always regenerate custom vector SVG diagrams for 100% reproducibility
    generate_diagrams.main()

    # 2. Build HTML and verify all referenced images exist
    html_str = build_html()
    OUT_HTML.write_text(html_str, encoding="utf-8")
    print(f"Wrote {OUT_HTML.relative_to(REPO_ROOT)} ({len(html_str):,} bytes)")

    # 3. Render A4 PDF via WeasyPrint
    weasyprint.HTML(string=html_str, base_url=str(BOOKLET_DIR)).write_pdf(str(OUT_PDF))
    size_kb = OUT_PDF.stat().st_size / 1024.0

    # 4. Verify PDF opens cleanly and report page count
    reader = PdfReader(str(OUT_PDF))
    num_pages = len(reader.pages)
    print(f"Wrote {OUT_PDF.relative_to(REPO_ROOT)} — {num_pages} pages, {size_kb:.1f} KB")
    if num_pages < 10:
        raise RuntimeError(f"Unexpectedly low page count: {num_pages}")


if __name__ == "__main__":
    main()
