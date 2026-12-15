"""Shared coordinates, CAD path resolution, and camera helpers for HUMAN ON DISPLAY v2 (W18b)."""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RENDERS_ROOT = REPO_ROOT / "renders"

# Extra CAD fallback directory (opt-in only via HOD_EXTRA_CAD_DIR)
_extra_cad_env = os.environ.get("HOD_EXTRA_CAD_DIR") or os.environ.get("HOD_EXTRA_CAD")
EXTRA_CAD_ROOT: Path | None = Path(_extra_cad_env) if _extra_cad_env else None

# Board dimensions (mm) — landscape 914 x 610 mm, total depth ~90 mm
BOARD_W = 914.0
BOARD_H = 610.0
BOARD_THICK = 9.0
REAR_CAVITY = 36.0
FRAME_W = 24.0
FRAME_DEPTH = 22.0
EXT_DEPTH = 72.0  # Continuous matte-black shadow-box perimeter depth

# World placement: artwork hangs vertically on a dark gallery wall at eye level
WALL_Z_CENTER = 1.45  # meters above floor
SCALE = 0.001  # 1 mm = 0.001 m


def svg_to_board(sx: float, sy: float) -> tuple[float, float]:
    """Convert canonical Y-down coords (docs/LAYOUT.md, docs/integration_positions.json) to Y-up board coords (mm)."""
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


# Orphan static gears removed per docs/ART_DIRECTION.md & docs/LAYOUT.md (zero floating corner gears)
ORPHAN_STATIC_IDS = {
    "STATIC_03_deep_ll",
    "STATIC_04_deep_lc",
    "STATIC_05_deep_top",
    "STATIC_06_deep_ur",
    "STATIC_07_deep_lr",
}

# Canonical board Y-up coordinates (mm) reconciled from docs/integration_positions.json (W20/W23) & docs/LAYOUT.md (W26)
FEATURES = {
    "heart": svg_to_board(190, 240),            # (190, 370) upper-left
    "ratchet": svg_to_board(280, 310),          # (280, 300) W5 HEART_01_escapement
    "escapement_anchor": svg_to_board(280, 279),  # (280, 331) W5 MECH_escapement_anchor
    "bellows": svg_to_board(554, 280),          # (554, 330) W9 A01-A03 recessed behind CP-2
    "bellows_crank": svg_to_board(430, 280),    # (430, 330) W9 A04 m=2.0 Z=30
    "bellows_pinion": svg_to_board(384.85, 280),  # (384.85, 330) W9 A05 m=2.0 Z=15
    "bellows_rocker": svg_to_board(492, 210),   # (492, 400) W9 A06 walking beam pivot
    "lung_big": svg_to_board(710, 440),         # (710, 170) lower-right
    "lung_small": svg_to_board(400, 470),       # (400, 140) lower-center-left (~sideways)
    "throat": svg_to_board(855, 140),           # (855, 470) exiled upper-right
    "voice_machine": svg_to_board(862, 265),    # (862, 345) bolted direct to CP-3 (no B01 tray)
    "equipment_tag": svg_to_board(846, 206),    # (846, 404) small tarnished STOP TALKING tag near throat
    # 4 Active Eyes per docs/ART_DIRECTION.md & docs/LAYOUT.md (Trapped eye cut; ring gear sits as passive idler)
    "eyes": {
        "dominant": svg_to_board(370, 140),     # (370, 470) 24mm acrylic reborn eye, torn flesh collar
        "rev4": svg_to_board(795, 330),         # (795, 280) cloudy blue-grey eye behind CP-3 + shutter wheel
        "crossed": svg_to_board(110, 470),      # (110, 140) 24mm acrylic eye behind X-stapled flesh shroud
        "hidden": svg_to_board(440, 330),       # (440, 280) pale grey-blue eye in deep shadow cavity under CP-2
    },
    "highway": {
        "supply_y": 610.0 - 365.0,              # 245.0 mm Y-up
        "return_y": 610.0 - 391.0,              # 219.0 mm Y-up (exact 26.0 mm W11 dual-rail spacing)
        "x0": 70.0,
        "x1": 865.0,
        "z_supply": 26.0,
        "z_return": 26.0,
        "valve": svg_to_board(715, 290),        # (715, 320) W23 reconciled W11 03_valve_*
        "clamps_x": [115.0, 215.0, 370.0, 475.0, 695.0, 775.0, 845.0],
        "pulse_chamber_x": 162.0,               # W23/W11 compliant silicone pulse bulb near heart feed
    },
    # 3 Dark inlets for optional dim-red lighting study (2-3 focal dark cavities per W18b)
    "dark_inlets": [
        {"name": "hidden_eye_inlet", "x": 440.0, "y": 280.0, "r": 56.0},
        {"name": "throat_inlet", "x": 862.0, "y": 330.0, "r": 46.0},
        {"name": "top_center_inlet", "x": 490.0, "y": 490.0, "r": 46.0},
    ],
    # Focal jammed gears (W23 canonical Y-down -> Y-up)
    "jammed_gears": [
        (255.0, 610.0 - 395.0, 28.0),           # STATIC_01_jammed_flesh -> (255, 215)
        (664.0, 610.0 - 234.0, 24.0),           # STATIC_02_jammed_right -> (664, 376)
    ],
    "trachea_torn_pt": svg_to_board(760, 230),  # (760, 380) severed mid-run
    "cam_tapper": svg_to_board(663.2, 488.6),   # (663.2, 121.4) W23 MECH_cam_tapper
}
