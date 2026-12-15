"""Shared coordinates, CAD path resolution, and camera helpers for HUMAN ON DISPLAY v2 renders (W18b).

All canonical positions are reconciled directly from docs/integration_positions.json
and docs/LAYOUT.md (canonical Y-down, top-left origin) and converted explicitly via
svg_to_board() into BoardRoot Y-up coordinates (bottom-left origin, +Z forward).
"""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RENDERS_ROOT = REPO_ROOT / "renders"

# Extra CAD fallback directory (opt-in only via HOD_EXTRA_CAD_DIR for unmerged sibling branches)
_extra_cad_env = os.environ.get("HOD_EXTRA_CAD_DIR") or os.environ.get("HOD_EXTRA_CAD")
EXTRA_CAD_ROOT: Path | None = Path(_extra_cad_env) if _extra_cad_env else None

# Board dimensions (mm) — landscape 914 x 610 mm, total depth ~90 mm
BOARD_W = 914.0
BOARD_H = 610.0
BOARD_THICK = 9.0
REAR_CAVITY = 36.0
FRAME_W = 22.0
FRAME_DEPTH = 24.0
EXT_DEPTH = 72.0  # Continuous matte-black shadow-box perimeter behind frame

# World placement: artwork hangs vertically on a dark gallery wall at eye level
WALL_Z_CENTER = 1.45  # meters above floor
SCALE = 0.001  # 1 mm = 0.001 m


def svg_to_board(sx: float, sy: float) -> tuple[float, float]:
    """Convert canonical Y-down coords (docs/LAYOUT.md, integration_positions.json) to board Y-up (mm)."""
    return (float(sx), BOARD_H - float(sy))


def board_to_world(bx: float, by: float, bz: float = 0.0) -> tuple[float, float, float]:
    """Convert board coords (mm, origin bottom-left, +Z forward) to Blender world (m).

    Wall lies behind +Y; artwork face is at Y=0 facing -Y (toward camera).
    """
    wx = (bx - BOARD_W * 0.5) * SCALE
    wy = -bz * SCALE
    wz = (by - BOARD_H * 0.5) * SCALE + WALL_Z_CENTER
    return (wx, wy, wz)


def resolve_cad(rel_path: str) -> Path | None:
    """Resolve a CAD STL path in repo first, then optional opt-in extra CAD fallback."""
    p = REPO_ROOT / rel_path
    if p.exists():
        return p
    if EXTRA_CAD_ROOT is not None:
        p2 = EXTRA_CAD_ROOT / rel_path
        if p2.exists():
            return p2
    return None


def gear_signature_to_filename(g: dict) -> str:
    """Mirror cad/gears/export_and_validate.py signature_to_filename()."""
    gtype = g["gear_type"]
    m = round(g["module"], 2)
    z = int(g["teeth"])
    hsign = int(g["helix_sign"])
    t = round(g["thickness"], 1)
    btype = g["bore_type"]
    bdia = round(g["bore_dia"], 2)
    mtype = g["motor_type"] or "none"
    crank = bool(g["crank_pin"])
    broken = tuple(g["broken_teeth"])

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


# Orphan static gears deleted per docs/ART_DIRECTION.md & docs/LAYOUT.md (zero floating corner gears)
DELETED_ORPHAN_GEARS = {
    "STATIC_04_deep_lc",
    "STATIC_05_deep_top",
    "STATIC_06_deep_ur",
    "STATIC_07_deep_lr",
}

# Canonical board Y-up coordinates (mm) reconciled from docs/integration_positions.json & docs/LAYOUT.md
FEATURES = {
    "heart": svg_to_board(190.0, 240.0),               # (190, 370) upper-left
    "ratchet": svg_to_board(280.0, 310.0),             # (280, 300) W5 HEART_01_escapement
    "escapement_anchor": svg_to_board(280.0, 279.0),   # (280, 331) W5 MECH_escapement_anchor
    "bellows": svg_to_board(554.0, 280.0),             # (554, 330) W9 bellows unit recessed behind CP-2
    "bellows_crank": svg_to_board(430.0, 280.0),       # (430, 330) W9 A04 30T crank gear
    "bellows_pinion": svg_to_board(384.85, 280.0),     # (384.85, 330) W9 A05 15T motor pinion
    "bellows_rocker": svg_to_board(492.0, 210.0),      # (492, 400) W9 A06 walking beam pivot
    "lung_big": svg_to_board(710.0, 440.0),            # (710, 170) lower-right
    "lung_small": svg_to_board(400.0, 470.0),          # (400, 140) lower-center-left
    "throat": svg_to_board(855.0, 140.0),              # (855, 470) exiled upper-right
    "voice_machine": svg_to_board(872.0, 260.0),       # (872, 350) W9 voice rig bolted direct to CP-3
    "equipment_tag": svg_to_board(850.0, 208.0),       # (850, 402) 72x20mm tarnished STOP TALKING tag near throat
    # Recommended default: 4 eyes (Trapped eye at (505, 250) cut per docs/ART_DIRECTION.md & docs/LAYOUT.md)
    "eyes": {
        "dominant": svg_to_board(370.0, 140.0),        # (370, 470) 24mm acrylic doll eye + torn flesh collar
        "rev4": svg_to_board(795.0, 330.0),            # (795, 280) macro photo iris behind CP-3 + asymmetric shutter
        "crossed": svg_to_board(110.0, 470.0),         # (110, 140) 24mm acrylic doll eye behind X-stapled flesh shroud
        "hidden": svg_to_board(440.0, 330.0),          # (440, 280) deep matte-black shadow cavity behind CP-2 lip
    },
    "highway": {
        "supply_y": 610.0 - 365.0,                     # 245.0 mm (Y-down 365)
        "return_y": 610.0 - 391.0,                     # 219.0 mm (Y-down 391; 26mm W11 dual-rail spacing)
        "x0": 70.0,
        "x1": 865.0,
        "z_supply": 28.0,
        "z_return": 28.0,
        "valve": svg_to_board(715.0, 290.0),           # (715, 320) canonical W11/W23 valve clearing REV4 by >30mm
        "clamps_x": [125.0, 210.0, 365.0, 480.0, 680.0, 820.0],
        "tees_supply_x": [300.0, 520.0, 715.0],
        "tees_return_x": [430.0, 650.0],
        "pulse_chamber_xy": svg_to_board(165.0, 365.0),
    },
    # Architectural sheet-metal cover plates (CP-1..3) per docs/LAYOUT.md & docs/REAL_MATERIALS.md
    "cover_plates": {
        "CP-1": {"x0": 60.0, "x1": 175.0, "y0": 180.0, "y1": 330.0, "z": 24.5},   # Y-down (60-175, 280-430)
        "CP-2": {"x0": 465.0, "x1": 635.0, "y0": 195.0, "y1": 415.0, "z": 35.5},  # Y-down (465-635, 195-415)
        "CP-3": {"x0": 745.0, "x1": 895.0, "y0": 225.0, "y1": 365.0, "z": 24.5},  # Y-down (745-895, 245-385)
    },
    # 3 dark inlets for optional dim-red internal accent lighting study
    "dark_inlets": [
        {"name": "hidden_eye_inlet", "x": 440.0, "y": 280.0, "r": 56.0},
        {"name": "throat_inlet", "x": 865.0, "y": 330.0, "r": 46.0},
        {"name": "top_center_inlet", "x": 490.0, "y": 490.0, "r": 46.0},
    ],
    # Surgical blood focal zones (STATIC_01 & STATIC_02 jammed gears)
    "jammed_gears": [
        (*svg_to_board(255.0, 395.0), 28.0),           # STATIC_01_jammed_flesh (255, 215)
        (*svg_to_board(664.0, 234.0), 24.0),           # STATIC_02_jammed_right (664, 376)
    ],
    "trachea_torn_pt": svg_to_board(760.0, 230.0),     # (760, 380)
    "chain_run": {
        "p1": svg_to_board(665.0, 552.0),              # (665, 58)
        "p2": svg_to_board(801.0, 542.0),              # (801, 68)
    },
    # W29 Compression Pass Mechanisms (canonical Y-down -> Board Y-up)
    "flywheel_upper": svg_to_board(544.87, 76.98),     # (544.87, 533.02) upper-center Ø76mm spoked flywheel
    "needle_valve": svg_to_board(312.0, 512.0),        # (312, 98) bottom-left-center 4mm capillary needle valve
    "tumbling_counter": svg_to_board(556.0, 534.0),    # (556, 76) bottom-center-right 3-drum cycle counter
}
