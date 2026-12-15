"""Shared coordinates, CAD path resolution, and camera helpers for HUMAN ON DISPLAY renders."""

import math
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
FRAME_W = 24.0
FRAME_DEPTH = 20.0
EXT_DEPTH = 72.0  # Matte-black printed depth extension behind Kmart wood frame

# World placement: artwork hangs vertically on a dark gallery wall at eye level
WALL_Z_CENTER = 1.45  # meters above floor
SCALE = 0.001  # 1 mm = 0.001 m


def svg_to_board(sx: float, sy: float) -> tuple[float, float]:
    """Convert docs/LAYOUT.md SVG-style Y-down coords to board Y-up coords (mm)."""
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


# Canonical board Y-up coordinates (mm) reconciled from docs/LAYOUT.md, D5_final.png, and W5 gear_layout.json
FEATURES = {
    "heart": svg_to_board(190, 240),          # (190, 370) upper-left
    "ratchet": (280.0, 300.0),                # matches HEART_01_escapement in W5
    "bellows": (475.0, 315.0),                # beside M2_01_bellows_crank (430, 330)
    "lung_big": svg_to_board(710, 440),       # (710, 170) lower-right
    "lung_small": svg_to_board(400, 470),     # (400, 140) lower-center-left
    "throat": svg_to_board(855, 140),         # (855, 470) exiled upper-right
    "voice_machine": (858.0, 385.0),          # right below throat, beside MECH_voice
    "plaque_center": (677.5, 29.0),           # x=600..755, y=16..42
    "eyes": {
        "dominant": svg_to_board(370, 140),   # (370, 470) upper-center-left
        "rev4": (795.0, 330.0),               # directly behind M3_01_rev4_occluder
        "crossed": svg_to_board(110, 470),    # (110, 140) lower-left
        "trapped": (505.0, 360.0),            # inside M2_02_trapped_eye ring
        "hidden": (440.0, 280.0),             # recessed inside dark inlet cavity
    },
    "highway": {
        "supply_y": 245.0,                    # 610 - 365
        "return_y": 218.0,                    # 610 - 392
        "x0": 70.0,
        "x1": 865.0,
        "z_supply": 28.0,
        "z_return": 26.0,
        "valve": (770.0, 310.0),              # 610 - 300
        "clamps_x": [125.0, 300.0, 430.0, 520.0, 650.0, 770.0, 845.0],
    },
    "dark_inlets": [
        {"name": "hidden_eye_inlet", "x": 440.0, "y": 280.0, "r": 58.0},
        {"name": "throat_inlet", "x": 865.0, "y": 330.0, "r": 46.0},
        {"name": "top_center_inlet", "x": 490.0, "y": 490.0, "r": 48.0},
        {"name": "bottom_left_inlet", "x": 200.0, "y": 75.0, "r": 46.0},
    ],
    "jammed_gears": [
        (255.0, 215.0, 28.0),                 # STATIC_01_jammed_flesh
        (720.0, 215.0, 24.0),                 # STATIC_02_jammed_right
    ],
    "trachea_torn_pt": (755.0, 382.0),
}
