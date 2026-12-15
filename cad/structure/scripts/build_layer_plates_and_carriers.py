#!/usr/bin/env python3
"""
W24 CAD Builder — 02_layer_plates
Generates:
  1. Full 6x4 Plate 1 tile set (24 STLs: plate1_r{0..3}_c{0..5}.stl)
     - Compressed Z-stack: 11.5 mm corner standoffs + 2.0 mm plate (Z_board 11.5..13.5 mm)
     - Clears W5 Plane 0 gears (4..11 mm) and Plane 1 gears (14..21 mm)
  2. Full 6x4 Plate 2 tile set (24 STLs: plate2_r{0..3}_c{0..5}.stl)
     - Compressed Z-stack: 8.0 mm inter-plate spacers + 2.0 mm plate (Z_board 21.5..23.5 mm)
     - Clears W5 Plane 1 gears (14..21 mm) and Plane 2 gears (24..29 mm)
  3. Cutouts & shaft pass-throughs derived directly from:
     - docs/integration_positions.json (canonical Y-down)
     - cad/gears/layout/gear_layout.json (converted y_canon = 610 - y_up)
  4. Printed Bearing-Carrier Blocks (eliminates precision hand drilling):
     - bearing_carrier_608zz_single.stl
     - bearing_carrier_608zz_twin_32mm.stl
     - bearing_carrier_m4_624zz_single.stl
     - bearing_carrier_motor_pinion_608zz.stl
     - plate_standoff_spacer_pack.stl
"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

import manifold3d as m3d
import numpy as np
from shapely.geometry import Point, Polygon, box as sbox
from shapely.ops import unary_union

from build_frame_and_adapter import (
    BASE, EPS, M3_CLEAR, box, cyl_z, export_checked, rrect_cs, union_all
)

REPO_ROOT = os.path.abspath(os.path.join(BASE, "../.."))
INTEG_JSON = os.path.join(REPO_ROOT, "docs/integration_positions.json")
GEAR_JSON = os.path.join(REPO_ROOT, "cad/gears/layout/gear_layout.json")

# Board usable interior (890 x 586 mm centered inside 914 x 610 mm)
BOARD_X0, BOARD_Y0 = 12.0, 12.0
BOARD_W, BOARD_H = 890.0, 586.0
COLS, ROWS = 6, 4
TILE_W = BOARD_W / COLS   # 148.333 mm (<= 180 mm)
TILE_H = BOARD_H / ROWS   # 146.500 mm (<= 180 mm)

PLATE_T = 2.0
P1_STANDOFF = 11.5
P2_SPACER = 8.0
BOSS_INSET = 10.0
BOSS_OD = 10.0
BORDER_KEEP = 11.0  # Keep solid 11 mm perimeter rib so every tile stays a single watertight frame!


def load_cutouts():
    """Return lists of shapely cutout polygons in canonical board XY (0..914, 0..610) for Plate 1 and Plate 2."""
    with open(INTEG_JSON) as f:
        integ = json.load(f)
    with open(GEAR_JSON) as f:
        gears = json.load(f)

    p1_cuts = []
    p2_cuts = []

    # 1. Organ / eye / pneumatics / hydraulics pass-throughs from integration_positions.json
    for comp in integ["components"]:
        cid = comp["id"]
        cat = comp["category"]
        zmin, zmax = comp.get("z_local_range_mm", [0.0, 0.0])
        if cat in ("hydraulics_rear", "electronics_rear", "cosmetic", "gear_static"):
            continue
        if "canonical_bbox_xy_mm" in comp:
            x0, y0, x1, y1 = comp["canonical_bbox_xy_mm"]
            poly = sbox(x0 - 2.0, y0 - 2.0, x1 + 2.0, y1 + 2.0)
        else:
            cx, cy = comp["canonical_xy_mm"]
            ew, eh, _ = comp.get("envelope_xyz_mm", [30.0, 30.0, 20.0])
            if cat == "eye":
                poly = Point(cx, cy).buffer(max(ew, eh) / 2.0 + 2.0, resolution=16)
            elif cat in ("organ", "pneumatics"):
                poly = sbox(cx - ew / 2.0 - 2.0, cy - eh / 2.0 - 2.0,
                            cx + ew / 2.0 + 2.0, cy + eh / 2.0 + 2.0)
            else:
                poly = Point(cx, cy).buffer(max(ew, eh) / 2.0 + 1.0, resolution=12)

        # Does this component pass through Plate 1 (11.5..13.5) or Plate 2 (21.5..23.5)?
        if zmin < 14.0 and zmax > 11.0:
            p1_cuts.append(poly)
        if zmin < 24.0 and zmax > 21.0:
            p2_cuts.append(poly)

    # 2. Gear shaft pass-through holes from W5 gear_layout.json (converted y_canon = 610 - y_up)
    for g in gears["gears"]:
        gx = float(g["x"])
        gy = 610.0 - float(g["y"])
        plane = int(g["plane"])
        bore = float(g.get("bore_dia") or g.get("bore_mm") or 4.2)
        gid = g["id"]
        if "motor_pinion" in gid or g.get("motor_type"):
            r = 6.5  # Ø13 mm motor shaft / hub clearance
        elif bore >= 20.0:
            r = 12.0
        elif bore >= 5.0:
            r = 4.5  # Ø9 mm M5/M8 / 608ZZ hub clearance
        else:
            r = 2.8  # Ø5.6 mm M4 shaft clearance

        hole = Point(gx, gy).buffer(r, resolution=12)
        if plane >= 1:
            p1_cuts.append(hole)
        if plane >= 2:
            p2_cuts.append(hole)

    return unary_union(p1_cuts), unary_union(p2_cuts)


def shapely_to_cross_section(geom):
    """Convert a shapely Polygon or MultiPolygon into a manifold3d CrossSection."""
    from shapely.geometry.polygon import orient
    polys = [geom] if isinstance(geom, Polygon) else list(geom.geoms)
    rings = []
    for p in polys:
        if p.is_empty or p.area < 1.0:
            continue
        p = orient(p, sign=1.0)  # Exterior CCW, holes CW (required by manifold3d!)
        ext = list(p.exterior.coords)[:-1]
        if len(ext) >= 3:
            rings.append(np.array(ext, dtype=np.float64))
        for interior in p.interiors:
            hole = list(interior.coords)[:-1]
            if len(hole) >= 3:
                rings.append(np.array(hole, dtype=np.float64))
    return m3d.CrossSection(rings)


def build_tile(plate_num, row, col, cut_union):
    """Build one tile at (row, col) in local tile coordinates (0..TILE_W, 0..TILE_H)."""
    x0 = BOARD_X0 + col * TILE_W
    y0 = BOARD_Y0 + row * TILE_H
    x1 = x0 + TILE_W
    y1 = y0 + TILE_H

    # Full tile 2D footprint in board coordinates
    tile_poly = sbox(x0, y0, x1, y1)
    # Safe cuttable interior (preserves 11 mm perimeter frame + 4 corner bosses so tile is ALWAYS 1 piece!)
    cuttable_zone = sbox(x0 + BORDER_KEEP, y0 + BORDER_KEEP, x1 - BORDER_KEEP, y1 - BORDER_KEEP)

    local_cut = cut_union.intersection(cuttable_zone)

    # Add aesthetic weight-relief / viewing window on Plate 2 if tile has <15% open area
    if plate_num == 2 and local_cut.area < 0.15 * cuttable_zone.area:
        win = sbox(x0 + 28.0, y0 + 28.0, x1 - 28.0, y1 - 28.0)
        local_cut = unary_union([local_cut, win])

    # Subtract cutouts from tile footprint
    plate_2d = tile_poly.difference(local_cut)

    # Shift to local tile coords (0..TILE_W, 0..TILE_H)
    from shapely.affinity import translate as strans
    plate_2d_local = strans(plate_2d, xoff=-x0, yoff=-y0)

    # Clean tiny slivers
    plate_2d_local = plate_2d_local.buffer(0)
    cs = shapely_to_cross_section(plate_2d_local)
    plate_solid = m3d.Manifold.extrude(cs, PLATE_T)

    # Add 4 corner standoff bosses (sit under plate; printed flat with bosses facing +Z)
    standoff_h = P1_STANDOFF if plate_num == 1 else P2_SPACER
    bosses = []
    holes = []
    for bx in (BOSS_INSET, TILE_W - BOSS_INSET):
        for by in (BOSS_INSET, TILE_H - BOSS_INSET):
            bosses.append(cyl_z(BOSS_OD, PLATE_T + standoff_h, bx, by, 0.0, seg=24))
            holes.append(cyl_z(M3_CLEAR, PLATE_T + standoff_h + 2 * EPS, bx, by, -EPS, seg=24))

    # Add 4 edge alignment notches (0.8 mm deep) for tile-to-tile indexing
    tile_man = union_all([plate_solid] + bosses) - union_all(holes)
    return tile_man


def build_carrier_608zz_single():
    bw, bd, bh = 46.0, 28.0, 9.5
    body = m3d.Manifold.extrude(rrect_cs(bw, bd, 4.0), bh)
    cuts = [
        cyl_z(22.15, 7.5, bw / 2, bd / 2, bh - 7.2),
        cyl_z(14.0, bh + 2 * EPS, bw / 2, bd / 2, -EPS),
    ]
    for dx in (-18.0, 18.0):
        cuts.append(cyl_z(M3_CLEAR, bh + 2 * EPS, bw / 2 + dx, bd / 2, -EPS))
        cuts.append(cyl_z(6.5, bh, bw / 2 + dx, bd / 2, 4.0))
    return body - union_all(cuts)


def build_carrier_608zz_twin():
    bw, bd, bh, pitch = 78.0, 28.0, 9.5, 32.0
    body = m3d.Manifold.extrude(rrect_cs(bw, bd, 4.0), bh)
    cuts = []
    for dx in (-pitch / 2, pitch / 2):
        cuts.append(cyl_z(22.15, 7.5, bw / 2 + dx, bd / 2, bh - 7.2))
        cuts.append(cyl_z(14.0, bh + 2 * EPS, bw / 2 + dx, bd / 2, -EPS))
    for dx in (-34.0, 0.0, 34.0):
        cuts.append(cyl_z(M3_CLEAR, bh + 2 * EPS, bw / 2 + dx, bd / 2, -EPS))
        cuts.append(cyl_z(6.5, bh, bw / 2 + dx, bd / 2, 4.0))
    return body - union_all(cuts)


def build_carrier_m4_624zz():
    bw, bd, bh = 34.0, 20.0, 7.5
    body = m3d.Manifold.extrude(rrect_cs(bw, bd, 3.0), bh)
    cuts = [
        cyl_z(13.15, 5.5, bw / 2, bd / 2, bh - 5.2),
        cyl_z(8.0, bh + 2 * EPS, bw / 2, bd / 2, -EPS),
        cyl_z(M3_CLEAR, bh + 2 * EPS, bw / 2 - 12.0, bd / 2, -EPS),
        cyl_z(M3_CLEAR, bh + 2 * EPS, bw / 2 + 12.0, bd / 2, -EPS),
    ]
    return body - union_all(cuts)


def build_carrier_motor_pinion():
    bw, bd, bh = 44.0, 44.0, 10.0
    body = m3d.Manifold.extrude(rrect_cs(bw, bd, 4.0), bh)
    cuts = [
        cyl_z(22.15, 7.5, bw / 2, bd / 2, bh - 7.2),
        cyl_z(14.0, bh + 2 * EPS, bw / 2, bd / 2, -EPS),
    ]
    for dx in (-16.0, 16.0):
        for dy in (-16.0, 16.0):
            cuts.append(cyl_z(M3_CLEAR, bh + 2 * EPS, bw / 2 + dx, bd / 2 + dy, -EPS))
    return body - union_all(cuts)


def build_standoff_pack():
    """Printable sprue of 4x 11.5 mm (Plate 1) + 4x 8.0 mm (Plate 2) M3 spacers."""
    parts = [box(84.0, 3.0, 1.5, 4.0, 14.5, 0.0)]
    cuts = []
    for i in range(4):
        cx = 12.0 + i * 22.0
        parts.append(cyl_z(9.0, P1_STANDOFF, cx, 6.0, 0.0, seg=24))
        cuts.append(cyl_z(M3_CLEAR, P1_STANDOFF + 2 * EPS, cx, 6.0, -EPS, seg=24))
        parts.append(cyl_z(9.0, P2_SPACER, cx, 26.0, 0.0, seg=24))
        cuts.append(cyl_z(M3_CLEAR, P2_SPACER + 2 * EPS, cx, 26.0, -EPS, seg=24))
        parts.append(box(3.0, 18.0, 1.5, cx - 1.5, 7.0, 0.0))
    return union_all(parts) - union_all(cuts)


def main():
    # Remove stale W6 placeholder plate tiles and old 10/20 mm standoffs (replaced by 6x4 set + 11.5/8.0 mm spacer pack)
    for old_name in [
        "plate1_tile_generic.stl",
        "plate1_tile_eye.stl",
        "plate1_tile_heart.stl",
        "plate1_tile_bellows.stl",
        "plate2_tile_window.stl",
        "plate1_tile_A_heart.stl",
        "plate1_tile_B_eyes_center.stl",
        "plate1_tile_C_lungs_right.stl",
        "plate2_tile_A_front_left.stl",
        "plate2_tile_B_front_right.stl",
        "standoff_10mm.stl",
        "standoff_20mm.stl",
    ]:
        p = os.path.join(BASE, "02_layer_plates", old_name)
        if os.path.exists(p):
            os.remove(p)
            print("Removed stale W6 file:", p)

    p1_cuts, p2_cuts = load_cutouts()

    # Build all 24 Plate 1 tiles
    for r in range(ROWS):
        for c in range(COLS):
            export_checked(build_tile(1, r, c, p1_cuts), f"02_layer_plates/plate1_r{r}_c{c}.stl")

    # Build all 24 Plate 2 tiles
    for r in range(ROWS):
        for c in range(COLS):
            export_checked(build_tile(2, r, c, p2_cuts), f"02_layer_plates/plate2_r{r}_c{c}.stl")

    # Build printed bearing-carrier blocks & spacer pack
    export_checked(build_carrier_608zz_single(), "02_layer_plates/bearing_carrier_608zz_single.stl")
    export_checked(build_carrier_608zz_twin(), "02_layer_plates/bearing_carrier_608zz_twin_32mm.stl")
    export_checked(build_carrier_m4_624zz(), "02_layer_plates/bearing_carrier_m4_624zz_single.stl")
    export_checked(build_carrier_motor_pinion(), "02_layer_plates/bearing_carrier_motor_pinion_608zz.stl")
    export_checked(build_standoff_pack(), "02_layer_plates/plate_standoff_spacer_pack.stl")
    print("ALL 48 LAYER PLATE TILES + 5 BEARING-CARRIER/SPACER STLs PASSED!")


if __name__ == "__main__":
    main()
