#!/usr/bin/env python3
"""
Gear Field Layout Engine & Programmatic Mesh Verifier
Project: HUMAN ON DISPLAY (Worker W5 + W23 Mechanical Integration Fixes)

Canonical Coordinate System (docs/INTEGRATION.md §0):
  - Origin (0, 0) at TOP-LEFT of 914 x 610 mm landscape Main Board front face
  - +X: Left -> Right (0 .. 914 mm)
  - +Y: Top  -> Bottom (0 .. 610 mm, Y-down)
  - +Z: Forward from Main Board front face (z_local = 0)

Depth Planes (aligned to clear W6 Layer Plate 1 Z=10..13.5 & Plate 2 Z=22.5..25.5):
  - Plane 0 (Deep):  Z = 1.5 ..  8.5 mm (7.0 mm thick)
  - Plane 1 (Mid):   Z = 14.5 .. 21.5 mm (7.0 mm thick)
  - Plane 2 (Front): Z = 26.5 .. 31.5 mm (5.0 mm thick)

Motor Architecture (W22 Community Validation + W23 Reconciliation):
  - M1, M2, M3, M4: 4x 28BYJ-48 5V steppers (19 mm depth, brushless-like life)
    via 4x ULN2003 + 1x MCP23017 I2C expander
  - Lung Crank (430, 280) is owned exclusively by W9 (A04 m=2.0 Z=30 + A05 Z=15)
    driven by dedicated 12V gearmotor on TB6612 #1 — duplicate removed from W5.
"""

import json
import math
import os
from collections import deque
from dataclasses import dataclass, field, asdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from gears_gen import (
    CENTER_DIST_ALLOWANCE_MM,
    nominal_center_distance,
    gear_radii,
)

BOARD_W = 914.0
BOARD_H = 610.0
MARGIN = 15.0
MIN_CLEARANCE = 1.5

# Depth planes (mm forward from Main Board front face z_local=0)
# Aligned to clear W6 Plate 1 (10.0..13.5) and Plate 2 (22.5..25.5)
PLANES = {
    0: {"name": "Deep",  "z_base": 1.5,  "thickness": 7.0, "color": "#4a5568"},
    1: {"name": "Mid",   "z_base": 14.5, "thickness": 7.0, "color": "#b7791f"},
    2: {"name": "Front", "z_base": 26.5, "thickness": 5.0, "color": "#c53030"},
}

# Canonical Y-down keep-out zones (x0, y0, x1, y1, planes_tuple, label)
KEEP_OUT_RECTS = [
    (26.0, 172.0, 262.0, 322.0, (0, 1, 2), "W15 Ribcage + Heart"),
    (525.0, 205.0, 635.0, 355.0, (0, 1, 2), "W9 Lung Bellows"),
    (70.0, 357.0, 865.0, 399.0, (2,),      "W11 Pipe Highway"),
    (160.0, 420.0, 760.0, 463.0, (2,),     "W11 Drip Gutter"),
    (832.0, 224.0, 914.0, 296.0, (0, 1, 2), "W9 Voice Machine"),
    (825.0, 100.0, 895.0, 185.0, (0, 1, 2), "Exiled Throat"),
    (435.0, 555.0, 480.0, 610.0, (0, 1, 2), "LD2450 Radar Window"),
]

# Canonical Y-down circular keep-out zones (cx, cy, radius, planes_tuple, label)
KEEP_OUT_CIRCLES = [
    (370.0, 140.0, 32.0, (0, 1, 2), "Eye 0 Dominant"),
    (110.0, 470.0, 31.0, (0, 1, 2), "Eye 2 Crossed-Out"),
    (440.0, 330.0, 31.0, (0, 1, 2), "Eye 4 Hidden"),
    (430.0, 280.0, 34.0, (0, 1, 2), "W9 Bellows Crank A04"),
    (384.85, 280.0, 19.0, (0, 1, 2), "W9 Lung Motor Pinion A05"),
    (715.0, 290.0, 24.0, (2,),      "W11 Throat Valve"),
    (400.0, 470.0, 46.0, (2,),      "Lung Small (P2 front relief)"),
    (710.0, 440.0, 56.0, (2,),      "Lung Big (P2 front relief)"),
]


@dataclass
class GearNode:
    id: str
    x: float
    y: float
    plane: int
    module: float
    teeth: int
    gear_type: str = "herringbone"   # herringbone | spur | helical | escape_wheel | occluder | sprocket | pulley | worm_wheel
    helix_sign: int = 1              # +1 or -1 for herringbone/helical, 0 for spur
    thickness: float = 7.0
    train: str = "M1"                # M1 | M2 | M3 | M4 | HEART | STATIC
    role: str = "idler"              # motor_pinion | anchor | idler | compound_lower | compound_upper | jammed | mechanism
    bore_type: str = "round"         # round | d_shaft | double_flat | trapped_eye_ring
    bore_dia: float = 4.2
    motor_type: str | None = None    # 28BYJ | N20 | JGA25 | None
    crank_pin: bool = False
    broken_teeth: list = field(default_factory=list)
    coaxial_parent: str | None = None
    speed_ratio: float = 0.0         # relative to driving motor (+CCW / -CW)
    notes: str = ""

    @property
    def r_pitch(self) -> float:
        if self.gear_type == "escape_wheel":
            return 20.0
        if self.gear_type == "occluder":
            return 0.5 * self.module * self.teeth  # rear drive gear pitch radius
        if self.gear_type == "sprocket":
            return 8.0 / (2.0 * math.sin(math.pi / self.teeth))
        if self.gear_type == "pulley":
            return (self.teeth * 3.0) / (2.0 * math.pi)
        return 0.5 * self.module * self.teeth

    @property
    def r_outer(self) -> float:
        if self.gear_type == "escape_wheel":
            return 22.0
        if self.gear_type == "occluder":
            return 42.0  # front paddle outer radius
        if self.gear_type == "sprocket":
            return self.r_pitch + 1.5
        if self.gear_type == "pulley":
            return self.r_pitch + 2.5
        return 0.5 * self.module * self.teeth + self.module


def _circle_intersects_rect(cx: float, cy: float, r: float,
                            x0: float, y0: float, x1: float, y1: float) -> bool:
    nx = max(x0, min(cx, x1))
    ny = max(y0, min(cy, y1))
    return math.hypot(cx - nx, cy - ny) < r


class GearLayoutBuilder:
    def __init__(self):
        self.gears: dict[str, GearNode] = {}
        self.meshes: list[tuple[str, str]] = []       # same-plane meshing edges
        self.coaxials: list[tuple[str, str]] = []     # cross-plane coaxial shafts
        self.mechanisms: list[dict] = []              # non-gear mechanism placements

    def _hits_keepout(self, x: float, y: float, plane: int, r_outer: float) -> str | None:
        for x0, y0, x1, y1, pls, lbl in KEEP_OUT_RECTS:
            if plane in pls and _circle_intersects_rect(x, y, r_outer + 1.0, x0, y0, x1, y1):
                return lbl
        for cx, cy, cr, pls, lbl in KEEP_OUT_CIRCLES:
            if plane in pls and math.hypot(x - cx, y - cy) < (r_outer + cr + 1.0):
                return lbl
        return None

    def _can_place(self, x: float, y: float, plane: int, r_outer: float,
                   ignore_ids: set[str] | None = None, margin: float = MARGIN,
                   check_keepouts: bool = True,
                   avoid_cross_plane_shafts: bool = False) -> bool:
        ignore = ignore_ids or set()
        if x - r_outer < margin or x + r_outer > BOARD_W - margin:
            return False
        if y - r_outer < margin or y + r_outer > BOARD_H - margin:
            return False
        if check_keepouts and self._hits_keepout(x, y, plane, r_outer) is not None:
            return False
        for gid, g in self.gears.items():
            if gid in ignore:
                continue
            d = math.hypot(x - g.x, y - g.y)
            if g.plane == plane:
                if d < (r_outer + g.r_outer + MIN_CLEARANCE):
                    return False
            elif avoid_cross_plane_shafts and d >= 0.5:
                # 6.5 mm covers Ø12 mm printed shaft spacer flange (6.0 mm radius) + 0.5 mm clearance
                if plane > g.plane and d < (g.r_outer + 6.5):
                    return False
                if plane < g.plane and d < (r_outer + 6.5):
                    return False
        if avoid_cross_plane_shafts and plane >= 1:
            # Keep Plane 1/2 shaft holes clear of the 11 mm solid perimeter rim of 6x4 Plate 1/2 tiles
            tx = (x - 12.0) % (890.0 / 6.0)
            ty = ((610.0 - y) - 12.0) % (586.0 / 4.0)
            if tx < 14.0 or tx > (890.0 / 6.0 - 14.0) or ty < 14.0 or ty > (586.0 / 4.0 - 14.0):
                return False
        return True

    def add_gear(self, node: GearNode, force: bool = False) -> GearNode:
        if not force:
            if not self._can_place(node.x, node.y, node.plane, node.r_outer):
                ko = self._hits_keepout(node.x, node.y, node.plane, node.r_outer)
                raise RuntimeError(
                    f"Collision placing {node.id} at ({node.x:.1f}, {node.y:.1f}) plane {node.plane}"
                    + (f" [keep-out: {ko}]" if ko else "")
                )
        self.gears[node.id] = node
        return node

    def add_meshed(
        self,
        new_id: str,
        parent_id: str,
        teeth: int,
        angle_deg: float,
        gear_type: str | None = None,
        role: str = "idler",
        bore_type: str = "round",
        bore_dia: float = 4.2,
        motor_type: str | None = None,
        notes: str = "",
        check_keepouts: bool = True,
        avoid_cross_plane_shafts: bool = False,
    ) -> GearNode | None:
        p = self.gears[parent_id]
        m = p.module
        cd = nominal_center_distance(p.teeth, teeth, m)
        rad = math.radians(angle_deg)
        nx = p.x + cd * math.cos(rad)
        ny = p.y + cd * math.sin(rad)
        gtype = gear_type or p.gear_type
        if gtype == "occluder":
            gtype = "spur"
        r_out = 0.5 * m * teeth + m
        if not self._can_place(
            nx, ny, p.plane, r_out, ignore_ids={parent_id},
            check_keepouts=check_keepouts,
            avoid_cross_plane_shafts=avoid_cross_plane_shafts,
        ):
            return None
        h_sign = -p.helix_sign if gtype in ("herringbone", "helical") else 0
        node = GearNode(
            id=new_id, x=round(nx, 4), y=round(ny, 4), plane=p.plane,
            module=m, teeth=teeth, gear_type=gtype, helix_sign=h_sign,
            thickness=p.thickness, train=p.train, role=role,
            bore_type=bore_type, bore_dia=bore_dia, motor_type=motor_type,
            notes=notes,
        )
        self.gears[new_id] = node
        self.meshes.append((parent_id, new_id))
        return node

    def add_coaxial(
        self,
        new_id: str,
        parent_id: str,
        new_plane: int,
        module: float,
        teeth: int,
        gear_type: str = "herringbone",
        helix_sign: int = 1,
        role: str = "compound_upper",
        notes: str = "",
        check_keepouts: bool = True,
    ) -> GearNode:
        p = self.gears[parent_id]
        r_out = 0.5 * module * teeth + module
        if not self._can_place(p.x, p.y, new_plane, r_out, check_keepouts=check_keepouts):
            raise RuntimeError(f"Collision placing coaxial {new_id} on plane {new_plane} at ({p.x:.1f}, {p.y:.1f})")
        node = GearNode(
            id=new_id, x=p.x, y=p.y, plane=new_plane,
            module=module, teeth=teeth, gear_type=gear_type,
            helix_sign=helix_sign if gear_type in ("herringbone", "helical") else 0,
            thickness=PLANES[new_plane]["thickness"],
            train=p.train, role=role, bore_dia=p.bore_dia,
            coaxial_parent=parent_id, notes=notes,
        )
        self.gears[new_id] = node
        self.coaxials.append((parent_id, new_id))
        return node

    def try_add_near_angle(self, new_id: str, parent_id: str, teeth: int,
                           preferred_angles: list[float], **kwargs) -> GearNode | None:
        if parent_id not in self.gears:
            return None
        base = preferred_angles[0] if preferred_angles else 0.0
        sweep = list(preferred_angles)
        for delta in range(10, 181, 10):
            sweep.append(base + delta)
            sweep.append(base - delta)
        for ang in sweep:
            g = self.add_meshed(new_id, parent_id, teeth, ang, **kwargs)
            if g is not None:
                return g
        return None


def build_layout() -> GearLayoutBuilder:
    b = GearLayoutBuilder()

    # =========================================================================
    # TRAIN M1: Primary Drive (28BYJ-48 5V stepper + slip clutch on M1_01)
    # Anchor: Big drive gear at (308, 195) Y-down (clears W15 ribcage X<=262
    #         and Dominant Eye (370, 140)) + upper-left cluster above ribcage
    # =========================================================================
    b.add_gear(GearNode(
        id="M1_01_big_drive", x=308.0, y=195.0, plane=1,
        module=2.5, teeth=32, gear_type="herringbone", helix_sign=1,
        thickness=7.0, train="M1", role="anchor", bore_dia=5.2,
        notes="ANCHOR: Big drive gear at (308,195) Y-down, m=2.5 Z=32 (fitted with slip clutch)"
    ))
    b.try_add_near_angle(
        "M1_00_motor_pinion", "M1_01_big_drive", 12, [-110, -100, -120, -90, 90],
        role="motor_pinion", bore_type="double_flat", bore_dia=5.1, motor_type="28BYJ",
        notes="MOTOR M1: 28BYJ-48 5V stepper (5mm double-flat, m=2.5 z=12, 19mm cavity depth)"
    )
    b.try_add_near_angle("M1_02_heavy_upper", "M1_01_big_drive", 20, [-145, -135, -155, -125],
                         notes="m=2.5 heavy transfer above ribcage")
    b.try_add_near_angle("M1_03_heavy_top", "M1_02_heavy_upper", 16, [-90, -75, -105, -60],
                         notes="m=2.5 upper-mid visual gear")
    b.try_add_near_angle("M1_04_heavy_left", "M1_02_heavy_upper", 22, [180, 170, 190, 160],
                         notes="m=2.5 bridging into upper-left above heart")

    # Coaxial step-down Plane 1 -> Plane 0 (m=2.0) for upper-left cluster (Y < 165, clear of ribcage!)
    b.add_coaxial("M1_05_p0_hub", "M1_04_heavy_left", new_plane=0, module=2.0, teeth=18,
                  helix_sign=1, role="compound_lower",
                  notes="Coaxial transfer Plane 1 -> Plane 0 (m=2.0)")
    b.try_add_near_angle("M1_06_ul_core", "M1_05_p0_hub", 24, [-120, -105, -135, -90],
                         notes="Upper-left dense cluster core (clear of W15 ribcage)")
    b.try_add_near_angle("M1_07_ul_w", "M1_06_ul_core", 18, [175, 165, 185, 155])
    b.try_add_near_angle("M1_08_ul_nw", "M1_07_ul_w", 16, [-120, -135, -105, -150])
    b.try_add_near_angle("M1_09_ul_e", "M1_06_ul_core", 20, [0, -15, 15, -30])
    b.try_add_near_angle("M1_10_ul_ne", "M1_09_ul_e", 18, [-15, 0, -30, 15])
    b.try_add_near_angle("M1_11_top_mid", "M1_10_ul_ne", 22, [10, 25, -5, 40])
    b.try_add_near_angle("M1_12_mid_l", "M1_01_big_drive", 16, [85, 95, 75, 105])

    # Coaxial pop-up to Plane 2 front accents
    b.add_coaxial("M1_14_p2_accent1", "M1_06_ul_core", new_plane=2, module=2.0, teeth=14,
                  helix_sign=-1, role="compound_upper", notes="Plane 2 front accent above heart")
    b.try_add_near_angle("M1_15_p2_accent2", "M1_14_p2_accent1", 18, [10, 25, -5, 40])

    # --- W29 Compression Extensions for Train M1 ---
    # Top-left edge push (reaching Y ~ 35..65)
    b.try_add_near_angle("M1_16_top_edge1", "M1_08_ul_nw", 18, [-80, -70, -90, -60, -100],
                         notes="W29 top-left edge reach")
    b.try_add_near_angle("M1_17_top_edge2", "M1_09_ul_e", 18, [-75, -65, -85, -55, -95],
                         notes="W29 top-left-center edge reach")
    b.try_add_near_angle("M1_18_top_edge3", "M1_11_top_mid", 20, [-75, -65, -85, -55, -100],
                         notes="W29 top edge left of dominant eye")
    b.try_add_near_angle("M1_19_top_p1_l", "M1_03_heavy_top", 16, [-140, -130, -150, -120],
                         notes="W29 Plane 1 upper-left density")

    # South & West root branch behind Pipe Highway (Plane 0 directly from M1_05_p0_hub at (300.3, 309.8))
    b.try_add_near_angle("M1_21_s1", "M1_05_p0_hub", 22, [85, 95, 75, 105],
                         notes="W29 Plane 0 root diving south behind Pipe Highway")
    b.try_add_near_angle("M1_22_s2", "M1_21_s1", 24, [100, 90, 110, 80])
    b.try_add_near_angle("M1_23_s3", "M1_22_s2", 22, [95, 85, 105, 115])
    b.try_add_near_angle("M1_24_s4_bot", "M1_23_s3", 20, [95, 105, 85, 120],
                         notes="W29 bottom-center-left edge reach")
    b.try_add_near_angle("M1_25_s5_bot_e", "M1_24_s4_bot", 18, [15, 5, 25, -5, 35],
                         notes="W29 bottom-edge reach toward lung small")
    b.try_add_near_angle("M1_26_s6_bot_e2", "M1_25_s5_bot_e", 20, [10, 0, 20, -10],
                         notes="W29 bottom-edge under lung small")
    b.try_add_near_angle("M1_26b_bot_edge", "M1_25_s5_bot_e", 18, [85, 95, 75, 105, 65],
                         notes="W29 bottom frame edge push (Y~555)")
    b.try_add_near_angle("M1_26c_bot_edge_w", "M1_24_s4_bot", 18, [95, 105, 85, 115],
                         notes="W29 bottom-left-center frame edge push (Y~555)")
    b.try_add_near_angle("M1_27_s7_bot_w", "M1_24_s4_bot", 22, [175, 165, 185, 155],
                         notes="W29 bottom-left reach")
    b.try_add_near_angle("M1_28_s8_bot_w2", "M1_27_s7_bot_w", 18, [175, 165, 185, 155],
                         notes="W29 bottom-left corner reach")
    b.try_add_near_angle("M1_29_s9_bot_w3", "M1_28_s8_bot_w2", 16, [180, 170, 190, 150],
                         notes="W29 far bottom-left edge pressure")
    b.try_add_near_angle("M1_29b_bot_sw", "M1_28_s8_bot_w2", 16, [100, 90, 110, 80, 120],
                         notes="W29 bottom-left edge (Y~555)")

    # Westward fork behind Pipe Highway reaching LEFT FRAME EDGE (X ~ 45..65, Y ~ 340..420)
    b.try_add_near_angle("M1_30_w1", "M1_22_s2", 20, [175, 165, 185, 155])
    b.try_add_near_angle("M1_31_w2", "M1_30_w1", 22, [175, 165, 185, 155])
    b.try_add_near_angle("M1_32_w3", "M1_31_w2", 20, [180, 170, 190, 160])
    b.try_add_near_angle("M1_33_w4_edge", "M1_32_w3", 18, [180, 170, 190, 160],
                         notes="W29 left frame edge reach below ribcage")
    b.try_add_near_angle("M1_34_w5_sw", "M1_33_w4_edge", 16, [105, 95, 115, 85, 125],
                         notes="W29 lower-left edge above crossed-out eye")
    b.try_add_near_angle("M1_35_w6_bot_corner", "M1_34_w5_sw", 18, [110, 100, 120, 90, 130])

    # Coaxial Plane 1 mid-layer over lower-left/lower-center void (between Crossed-Out Eye & Lung Small)
    if "M1_23_s3" in b.gears:
        b.add_coaxial("M1_36_p1_ll1", "M1_23_s3", new_plane=1, module=2.0, teeth=18,
                      helix_sign=-1, role="compound_upper",
                      notes="W29 Plane 1 depth layer in lower-left/center void")
        b.try_add_near_angle("M1_37_p1_ll2", "M1_36_p1_ll1", 22, [170, 160, 180, 150])
        b.try_add_near_angle("M1_38_p1_ll3", "M1_37_p1_ll2", 18, [120, 110, 130, 100],
                             avoid_cross_plane_shafts=True)
        b.try_add_near_angle("M1_39_p1_ll4", "M1_36_p1_ll1", 20, [30, 20, 40, 10, 50])

    # =========================================================================
    # HEART-PULSE RATCHET / ESCAPEMENT ANCHOR at canonical (280, 310) Y-down
    # =========================================================================
    b.add_gear(GearNode(
        id="HEART_01_escapement", x=280.0, y=310.0, plane=2,
        module=2.0, teeth=15, gear_type="escape_wheel", helix_sign=0,
        thickness=5.0, train="HEART", role="anchor", bore_dia=4.2,
        notes="ANCHOR: Heart-pulse ratchet/escapement wheel at canonical (280,310) Y-down"
    ), force=True)
    b.mechanisms.append({
        "id": "MECH_escapement_anchor",
        "type": "escapement_anchor",
        "x": 280.0, "y": 279.0, "plane": 2,
        "paired_with": "HEART_01_escapement",
        "notes": "Anchor pallet fork pivoted 31mm above escape wheel at (280,279) Y-down; ticked by PCA9685 9g servo"
    })

    # =========================================================================
    # TRAIN M2: Trapped-Eye Gear (505, 250) + Upper-Center Field (430..600, 60..195)
    # NOTE: Bellows crank (430, 280) is owned exclusively by W9 (A04/A05) on dedicated
    #       12V lung gearmotor — duplicate removed from W5!
    # =========================================================================
    b.add_gear(GearNode(
        id="M2_02_trapped_eye", x=505.0, y=250.0, plane=1,
        module=2.0, teeth=32, gear_type="herringbone", helix_sign=1,
        thickness=7.0, train="M2", role="anchor", bore_type="trapped_eye_ring", bore_dia=42.0,
        notes="ANCHOR: Trapped-eye hollow ring gear at canonical (505,250) Y-down, rp=32.0mm"
    ), force=True)

    # Motor M2 (28BYJ-48 5V stepper) meshing with M2_02_trapped_eye at upper-left (clear of Crank & Bellows)
    b.try_add_near_angle(
        "M2_00_motor_pinion", "M2_02_trapped_eye", 14, [-140, -135, -145, -130, -150],
        role="motor_pinion", bore_type="double_flat", bore_dia=5.1, motor_type="28BYJ",
        notes="MOTOR M2: 28BYJ-48 5V stepper (5mm double-flat, m=2.0 z=14, fitted with slip clutch)"
    )

    # Upper-center branch from M2_02_trapped_eye filling top-center field above Bellows
    b.try_add_near_angle("M2_03_up_mid", "M2_02_trapped_eye", 16, [-105, -100, -110, -95])
    b.try_add_near_angle("M2_04_up_top", "M2_03_up_mid", 22, [-75, -65, -85, -55])
    b.try_add_near_angle("M2_05_up_left", "M2_04_up_top", 18, [175, 165, 185, 155])
    b.try_add_near_angle("M2_06_up_right", "M2_04_up_top", 20, [5, 15, -5, 25])
    b.try_add_near_angle("M2_07_up_far_r", "M2_06_up_right", 18, [10, 20, 0, 30])
    b.try_add_near_angle("M2_08_up_far_l", "M2_05_up_left", 20, [-145, -155, -135, -165])

    # Coaxial Plane 0 deep layer under upper-center field for 3-plane richness
    b.add_coaxial("M2_09_p0_top1", "M2_04_up_top", new_plane=0, module=2.0, teeth=18,
                  helix_sign=1, role="compound_lower", notes="Plane 0 deep layer in upper-center")
    b.try_add_near_angle("M2_10_p0_top2", "M2_09_p0_top1", 24, [-160, -150, -170, -140])
    b.try_add_near_angle("M2_11_p0_top3", "M2_09_p0_top1", 22, [20, 30, 10, 40])
    b.try_add_near_angle("M2_12_p0_top4", "M2_11_p0_top3", 18, [-60, -70, -50, -80])

    # Coaxial Plane 2 front accent over upper-center
    b.add_coaxial("M2_13_p2_front", "M2_06_up_right", new_plane=2, module=2.0, teeth=14,
                  helix_sign=1, role="compound_upper")
    b.try_add_near_angle("M2_14_p2_front2", "M2_13_p2_front", 18, [-135, -125, -145, -115])

    # --- W29 Compression Extensions for Train M2 (Top-Center Edge + Upper Flywheel) ---
    b.try_add_near_angle("M2_15_top_c1", "M2_08_up_far_l", 18, [-90, -80, -100, -70, -110],
                         notes="W29 top-center-left edge reach",
                         avoid_cross_plane_shafts=True)
    b.try_add_near_angle("M2_16_top_c2", "M2_05_up_left", 16, [-85, -75, -95, -65],
                         notes="W29 top-center edge reach",
                         avoid_cross_plane_shafts=True)
    b.try_add_near_angle("M2_17_top_c3", "M2_07_up_far_r", 20, [-80, -70, -90, -60, -100],
                         notes="W29 top-center-right edge reach (flywheel drive)",
                         avoid_cross_plane_shafts=True)
    b.try_add_near_angle("M2_18_p0_top5", "M2_10_p0_top2", 20, [-100, -90, -110, -80],
                         notes="W29 Plane 0 top-center edge reach",
                         avoid_cross_plane_shafts=True)
    b.try_add_near_angle("M2_19_p0_top6", "M2_12_p0_top4", 20, [-75, -65, -85, -55, -100],
                         notes="W29 Plane 0 top-center-right reach",
                         avoid_cross_plane_shafts=True)
    b.try_add_near_angle("M2_20_p0_top7", "M2_18_p0_top5", 16, [180, 170, 190, 160],
                         notes="W29 Plane 0 bridge above dominant eye",
                         avoid_cross_plane_shafts=True)
    b.try_add_near_angle("M2_21_top_edge_l", "M2_15_top_c1", 18, [-85, -95, -75, -105, -65],
                         notes="W29 top-center-left frame edge push (Y~55)",
                         avoid_cross_plane_shafts=True)
    b.try_add_near_angle("M2_22_top_edge_c", "M2_21_top_edge_l", 20, [0, 10, -10, 20],
                         notes="W29 top-center frame edge push (Y~55)",
                         avoid_cross_plane_shafts=True)
    b.try_add_near_angle("M2_23_top_edge_r", "M2_19_p0_top6", 18, [-85, -95, -75, -105, -65],
                         notes="W29 top-center-right frame edge push (Y~55)",
                         avoid_cross_plane_shafts=True)
    b.try_add_near_angle("M2_24_top_edge_e", "M2_23_top_edge_r", 18, [5, -5, 15, -15],
                         notes="W29 top-center-right bridge (Y~55)",
                         avoid_cross_plane_shafts=True)

    # Upper-Zone Weighted Spoked Flywheel (W29 Mechanism #1 — coaxial on Plane 2 over top-center M2 gear)
    fw_host = b.gears.get("M2_23_top_edge_r") or b.gears.get("M2_17_top_c3") or b.gears.get("M2_07_up_far_r")
    if fw_host is not None:
        b.mechanisms.append({
            "id": "MECH_flywheel",
            "type": "flywheel",
            "x": fw_host.x, "y": fw_host.y, "plane": 2,
            "outer_radius_mm": 36.0,
            "paired_with": fw_host.id,
            "notes": "W29 Ø72mm weighted 6-spoke flywheel crowding upper-center frame edge, driven coaxially by Train M2"
        })

    # =========================================================================
    # TRAIN M3: Right-Upper Cluster (660, 190) + REV4 Occluder (795, 330)
    #           + Plane 0 South Branch -> Cam-Tapper hitting Flesh P-b (655, 500)
    # =========================================================================
    b.add_gear(GearNode(
        id="M3_01_rev4_occluder", x=795.0, y=330.0, plane=1,
        module=2.0, teeth=24, gear_type="occluder", helix_sign=0,
        thickness=7.0, train="M3", role="anchor", bore_dia=4.2,
        notes="ANCHOR: REV4 wide-tooth occluding gear at canonical (795,330) Y-down, m=2.0 Z=24 rear spur"
    ), force=True)
    # Spur driver meshing with M3_01_rev4_occluder's rear z=24 spur ring (upper-left, clearing Supply Main Y=365)
    b.try_add_near_angle(
        "M3_02_occ_driver", "M3_01_rev4_occluder", 14, [-125, -115, -135, -105],
        gear_type="spur", notes="Spur pinion meshing with REV4 occluder rear ring"
    )
    # Coaxial herringbone gear on Plane 0 behind M3_02_occ_driver -> quiet right-upper cluster
    b.add_coaxial(
        "M3_03_p0_bridge", "M3_02_occ_driver", new_plane=0, module=2.0, teeth=22,
        gear_type="herringbone", helix_sign=1, role="compound_lower",
        notes="Coaxial bridge from REV4 spur pinion to quiet herringbone Plane 0 cluster"
    )
    b.try_add_near_angle("M3_04_c660_e", "M3_03_p0_bridge", 22, [-115, -105, -125, -95],
                         notes="Steps up from REV4 into upper-right cluster")
    b.try_add_near_angle("M3_05_c660_core", "M3_04_c660_e", 26, [-140, -130, -150, -120],
                         notes="Core gear at upper-right (660,190) cluster")
    # Motor M3 (28BYJ-48 5V stepper) driving M3_05_c660_core on Plane 0 (well clear of bellows!)
    b.try_add_near_angle(
        "M3_00_motor_pinion", "M3_05_c660_core", 12, [-90, -75, -105, -60],
        role="motor_pinion", bore_type="double_flat", bore_dia=5.1, motor_type="28BYJ",
        notes="MOTOR M3: 28BYJ-48 5V stepper (5mm double-flat, m=2.0 z=12, 19mm cavity depth)"
    )
    b.try_add_near_angle("M3_06_c660_nw", "M3_05_c660_core", 20, [-160, -150, -170, -140])
    b.try_add_near_angle("M3_07_c660_top", "M3_06_c660_nw", 22, [-45, -35, -55, -25])
    b.try_add_near_angle("M3_08_c660_ne", "M3_04_c660_e", 20, [-40, -30, -50, -20])
    b.try_add_near_angle("M3_09_ur_high", "M3_08_c660_ne", 18, [-75, -65, -85, -55])
    b.try_add_near_angle("M3_10_ur_far", "M3_09_ur_high", 16, [-145, -135, -155, -125])

    # Coaxial Plane 1 gears over upper-right cluster for 3-depth visual richness
    b.add_coaxial("M3_11_p1_top1", "M3_05_c660_core", new_plane=1, module=2.0, teeth=18,
                  helix_sign=-1, role="compound_upper", notes="Plane 1 upper layer in right cluster")
    b.try_add_near_angle("M3_12_p1_top2", "M3_11_p1_top1", 22, [-85, -75, -95, -65])
    b.try_add_near_angle("M3_13_p1_top3", "M3_12_p1_top2", 16, [180, 170, 190, 160])

    # Plane 0 south branch from M3_03_p0_bridge behind Pipe Highway -> Cam-Tapper at Flesh P-b (655, 500)!
    b.try_add_near_angle("M3_14_south1", "M3_03_p0_bridge", 22, [130, 120, 140, 110],
                         notes="Steps down-left behind Pipe Highway toward Flesh P-b")
    b.try_add_near_angle("M3_15_south2", "M3_14_south1", 24, [115, 105, 125, 95])
    b.try_add_near_angle("M3_16_south3", "M3_15_south2", 22, [115, 105, 125, 95])
    b.try_add_near_angle("M3_17_south4", "M3_16_south3", 20, [115, 105, 125, 95])
    g_prev = b.gears["M3_17_south4"]
    ang_to_pb = math.degrees(math.atan2(500.0 - g_prev.y, 655.0 - g_prev.x))
    b.try_add_near_angle("M3_18_cam_drive", "M3_17_south4", 22, [ang_to_pb, ang_to_pb + 10, ang_to_pb - 10],
                         notes="Drives coaxial cam-tapper lobe on Plane 2 hitting Flesh P-b (655,500)")

    g_cam_drv = b.gears["M3_18_cam_drive"]
    b.mechanisms.append({
        "id": "MECH_cam_tapper",
        "type": "cam_tapper",
        "x": g_cam_drv.x, "y": g_cam_drv.y, "plane": 2,
        "paired_with": "M3_18_cam_drive",
        "target_flesh_xy": [655.0, 500.0],
        "notes": "2-lobe snail drop cam + pivoted rocker hammer tapping Flesh P-b at (655,500) Y-down"
    })

    # --- W29 Compression Extensions for Train M3 (Top-Right, Bottom-Center, Bottom-Right) ---
    # Top-right edge push (Y ~ 38..68, X ~ 640..865)
    b.try_add_near_angle("M3_19_top_r1", "M3_07_c660_top", 20, [-75, -65, -85, -55, -100],
                         notes="W29 top-right edge reach")
    b.try_add_near_angle("M3_20_top_r2", "M3_10_ur_far", 18, [-75, -65, -85, -55, -100],
                         notes="W29 top-right-center edge reach")
    b.try_add_near_angle("M3_21_top_r3", "M3_09_ur_high", 18, [-15, -5, -25, 5, -35],
                         notes="W29 far top-right edge above throat")
    b.try_add_near_angle("M3_22_top_r4", "M3_21_top_r3", 16, [-20, -10, -30, 0, -45],
                         notes="W29 upper-right corner reach")
    b.try_add_near_angle("M3_23_p1_tr", "M3_12_p1_top2", 18, [-60, -50, -70, -40, -80],
                         notes="W29 Plane 1 top-right depth")
    b.try_add_near_angle("M3_23b_top_edge1", "M3_19_top_r1", 18, [-85, -95, -75, -105, -65],
                         notes="W29 top-right frame edge push (Y~55)")
    b.try_add_near_angle("M3_23c_top_edge2", "M3_23b_top_edge1", 20, [0, 10, -10, 20],
                         notes="W29 top-right frame edge bridge (Y~55)")
    b.try_add_near_angle("M3_23d_top_edge3", "M3_23c_top_edge2", 18, [0, 10, -10, 20],
                         notes="W29 top-right corner above throat (Y~55)")
    b.try_add_near_angle("M3_23e_top_edge4", "M3_23d_top_edge3", 18, [0, 10, -10, 20],
                         notes="W29 far top-right frame corner (X~845, Y~55)")

    # Bottom-center void fill (X = 485..650, Y = 415..570 — between Lung Small and Lung Big!)
    b.try_add_near_angle("M3_24_bc1", "M3_16_south3", 22, [175, 165, 185, 155])
    b.try_add_near_angle("M3_25_bc2", "M3_24_bc1", 24, [175, 165, 185, 155])
    b.try_add_near_angle("M3_26_bc3", "M3_25_bc2", 20, [170, 160, 180, 150])
    b.try_add_near_angle("M3_27_bc4", "M3_26_bc3", 22, [95, 85, 105, 75, 115])
    b.try_add_near_angle("M3_28_bc5_bot", "M3_27_bc4", 18, [85, 95, 75, 105, 60],
                         notes="W29 bottom-center edge reach (clears radar window X=435..480)")
    b.try_add_near_angle("M3_29_bc6_bot_e", "M3_28_bc5_bot", 20, [10, 0, 20, -10])
    b.try_add_near_angle("M3_30_bc7_bot_e2", "M3_29_bc6_bot_e", 18, [5, -5, 15, -15])
    b.try_add_near_angle("M3_31_bc8_mid", "M3_25_bc2", 18, [95, 85, 105, 75])

    # Coaxial Plane 1 depth layer in bottom-center void (hosted on M3_26_bc3 to clear 6x4 tile rim)
    if "M3_26_bc3" in b.gears:
        b.add_coaxial("M3_32_p1_bc1", "M3_26_bc3", new_plane=1, module=2.0, teeth=18,
                      helix_sign=-1, role="compound_upper",
                      notes="W29 Plane 1 depth layer in bottom-center void")
        b.try_add_near_angle("M3_33_p1_bc2", "M3_32_p1_bc1", 22, [120, 110, 130, 100],
                             avoid_cross_plane_shafts=True)
        b.try_add_near_angle("M3_34_p1_bc3", "M3_33_p1_bc2", 18, [10, 0, 20, -10, 30],
                             avoid_cross_plane_shafts=True)

    # Bottom-right & Right edge push (X = 720..875, Y = 410..575)
    b.try_add_near_angle("M3_35_br1", "M3_15_south2", 20, [20, 10, 30, 0, 40])
    b.try_add_near_angle("M3_36_br2", "M3_35_br1", 22, [15, 5, 25, -5, 35])
    b.try_add_near_angle("M3_37_br3_edge", "M3_36_br2", 18, [10, 0, 20, -10, 30],
                         notes="W29 right frame edge reach below pipe return")
    b.try_add_near_angle("M3_38_br4_s", "M3_37_br3_edge", 20, [95, 85, 105, 75, 115],
                         notes="W29 lower-right edge reach")
    b.try_add_near_angle("M3_39_br5_corner", "M3_38_br4_s", 18, [95, 105, 85, 115],
                         notes="W29 bottom-right corner reach behind chain")
    b.try_add_near_angle("M3_39b_br_edge", "M3_39_br5_corner", 18, [85, 95, 75, 105, 65],
                         notes="W29 bottom-right frame corner push (X~855, Y~555)")
    b.try_add_near_angle("M3_40_br6_bot", "M3_18_cam_drive", 18, [85, 95, 75, 105],
                         notes="W29 bottom-right reach under cam tapper")
    b.try_add_near_angle("M3_41_br7_bot_e", "M3_40_br6_bot", 20, [5, -5, 15, -15])
    b.try_add_near_angle("M3_42_bc_bot_edge", "M3_28_bc5_bot", 18, [90, 80, 100, 70, 110],
                         notes="W29 bottom-center frame edge push (Y~555)")
    b.try_add_near_angle("M3_43_bc_bot_edge2", "M3_42_bc_bot_edge", 18, [0, 10, -10, 20],
                         notes="W29 bottom-center-right frame edge push (Y~555)")

    # Inline Capillary Needle Valve (W29 Mechanism #2 — lower-center-left manifold)
    b.mechanisms.append({
        "id": "MECH_needle_valve",
        "type": "needle_valve",
        "x": 318.0, "y": 548.0, "plane": 2,
        "paired_with": "capillary_return_manifold",
        "notes": "W29 inline brass-style needle valve regulating 4mm silicone capillary bottom-edge return loop"
    })

    # 3-Wheel Tumbling Counter (W29 Mechanism #3 — lower-center-right, ticked by M3 south branch)
    b.mechanisms.append({
        "id": "MECH_tumbling_counter",
        "type": "tumbling_counter",
        "x": 560.0, "y": 546.0, "plane": 2,
        "paired_with": "M3_34_p1_bc3" if "M3_34_p1_bc3" in b.gears else "M3_29_bc6_bot_e",
        "notes": "W29 3-wheel notched mechanical odometer counter in lower-center void, silently ticked by M3"
    })

    # =========================================================================
    # TRAIN M4: Slow Worm Drive Cluster on Upper-Left Edge at (75, 110) Y-down
    # Moved from (75, 300) -> (75, 110) to clear W15 Ribcage (X=26..262, Y=172..322) by >40mm!
    # =========================================================================
    b.add_gear(GearNode(
        id="M4_01_worm_wheel", x=75.0, y=110.0, plane=1,
        module=2.0, teeth=20, gear_type="worm_wheel", helix_sign=1,
        thickness=7.0, train="M4", role="anchor", bore_dia=4.2,
        notes="20:1 helical worm wheel at (75,110) Y-down (clears W15 ribcage Y>=172)"
    ))
    b.mechanisms.append({
        "id": "MECH_worm_drive",
        "type": "worm_screw_and_bracket",
        "x": round(75.0 - 27.15, 2), "y": 110.0, "plane": 1,
        "paired_with": "M4_01_worm_wheel",
        "notes": "MOTOR M4 (28BYJ-48 5V stepper) -> single-start worm screw (r_p=7.0mm, CD=27.15mm) in pillow-block bracket"
    })
    b.add_coaxial("M4_02_p0_slow1", "M4_01_worm_wheel", new_plane=0, module=2.0, teeth=16,
                  helix_sign=1, role="compound_lower")
    b.try_add_near_angle("M4_03_p0_slow2", "M4_02_p0_slow1", 20, [-45, -35, -55, -25])
    b.try_add_near_angle("M4_04_p0_slow3", "M4_03_p0_slow2", 16, [15, 5, 25, -5])
    b.try_add_near_angle("M4_05_p0_slow4", "M4_02_p0_slow1", 18, [30, 20, 40, 10])
    # --- W29 Compression Extensions for Train M4 (Top-Left Corner & Left Edge) ---
    b.try_add_near_angle("M4_06_tl_corner", "M4_03_p0_slow2", 18, [-155, -145, -165, -135, 180],
                         notes="W29 top-left frame corner reach")
    b.try_add_near_angle("M4_07_top_e1", "M4_04_p0_slow3", 20, [-20, -10, -30, 0, -40],
                         notes="W29 top-left band bridging toward M1")
    b.try_add_near_angle("M4_08_top_e2", "M4_07_top_e1", 18, [-5, 5, -15, 15],
                         notes="W29 top edge above heart")
    b.try_add_near_angle("M4_08b_top_e3", "M4_08_top_e2", 20, [-15, -5, -25, 5, -35],
                         notes="W29 top-left-center bridge above Motor M1 (Y~55)")
    b.try_add_near_angle("M4_08c_top_e4", "M4_08b_top_e3", 18, [-15, -5, -25, 5],
                         notes="W29 top edge approaching dominant eye (Y~55)")
    b.try_add_near_angle("M4_08d_tl_edge", "M4_07_top_e1", 16, [-85, -95, -75, -105],
                         notes="W29 top-left frame edge push (Y~48)")
    b.try_add_near_angle("M4_09_left_low", "M4_05_p0_slow4", 16, [85, 75, 95, 65],
                         notes="W29 left-side reach above ribcage")

    # =========================================================================
    # CHAIN & SPROCKETS RUN (Bottom-right, canonical Y-down)
    # =========================================================================
    b.add_gear(GearNode(
        id="MECH_sprocket_L", x=665.0, y=552.0, plane=2,
        module=2.0, teeth=12, gear_type="sprocket", helix_sign=0,
        thickness=4.5, train="M2", role="mechanism", bore_dia=4.2,
        notes="12T roller-chain drive sprocket (pitch 8.0mm) at canonical (665,552) Y-down"
    ))
    b.add_gear(GearNode(
        id="MECH_sprocket_R", x=801.0, y=542.0, plane=2,
        module=2.0, teeth=12, gear_type="sprocket", helix_sign=0,
        thickness=4.5, train="M2", role="mechanism", bore_dia=4.2,
        notes="12T roller-chain driven sprocket at canonical (801,542) Y-down (CD=136.4mm, 46 links)"
    ))
    b.mechanisms.append({
        "id": "MECH_chain_run",
        "type": "printable_chain",
        "x1": 665.0, "y1": 552.0, "x2": 801.0, "y2": 542.0, "plane": 2,
        "link_count": 46, "pitch_mm": 8.0,
        "notes": "Printable 8mm-pitch link chain run between sprockets (decorative/intermittent)"
    })

    # =========================================================================
    # THROAT DISENGAGED VOICE PULLEY (Moved (855,175) -> (818,250) Voice Machine Zone)
    # =========================================================================
    b.add_gear(GearNode(
        id="MECH_voice_pulley", x=818.0, y=250.0, plane=2,
        module=1.5, teeth=18, gear_type="pulley", helix_sign=0,
        thickness=9.7, train="STATIC", role="mechanism", bore_dia=4.2,
        notes="Disengaged HTD-3M board-side drive pulley at (818,250) beside W9 Voice Machine (872,260)"
    ))

    # =========================================================================
    # STATIC FLESH-JAMMED / COVER-BURIED FOSSIL GEARS (ZERO floating orphans!)
    # Every static gear has stripped teeth and is either crushed inside a flesh
    # patch (P-b, P-c, P-d) or half-buried under a sheet-metal cover plate.
    # =========================================================================
    static_specs = [
        ("STATIC_01_jammed_flesh", 255.0, 395.0, 1, 2.0, 26, [2, 3, 4], "Fossil jammed solid in P-d flesh web + stripped teeth"),
        ("STATIC_02_jammed_right", 700.0, 210.0, 1, 2.0, 22, [7, 8, 9], "Fossil jammed solid in upper-right flesh + stripped teeth"),
        ("STATIC_03_cp1_fossil",   118.0, 368.0, 1, 2.0, 24, [1, 2, 3], "Broken-train fossil half-buried under CP-1 inspection cutout"),
        ("STATIC_04_pc_fossil",    178.0, 540.0, 1, 2.0, 22, [5, 6, 7], "Crushed fossil inside P-c bottom-left flesh spill"),
        ("STATIC_05_pb_fossil",    635.0, 495.0, 1, 2.0, 24, [3, 4, 5], "Crushed fossil inside P-b lower-right flesh patch"),
    ]
    for sid, sx, sy, splane, sm, sz, sbroken, snote in static_specs:
        r_out = 0.5 * sm * sz + sm
        if b._can_place(sx, sy, splane, r_out):
            b.add_gear(GearNode(
                id=sid, x=sx, y=sy, plane=splane, module=sm, teeth=sz,
                gear_type="spur", helix_sign=0, thickness=PLANES[splane]["thickness"],
                train="STATIC", role="jammed" if sbroken else "static_texture",
                bore_dia=4.2, broken_teeth=sbroken, notes=snote
            ))
        else:
            placed = False
            for dx in (0, 12, -12, 24, -24, 36, -36):
                for dy in (0, 12, -12, 24, -24, 36, -36):
                    if b._can_place(sx + dx, sy + dy, splane, r_out):
                        b.add_gear(GearNode(
                            id=sid, x=sx + dx, y=sy + dy, plane=splane, module=sm, teeth=sz,
                            gear_type="spur", helix_sign=0, thickness=PLANES[splane]["thickness"],
                            train="STATIC", role="jammed" if sbroken else "static_texture",
                            bore_dia=4.2, broken_teeth=sbroken, notes=snote
                        ))
                        placed = True
                        break
                if placed:
                    break

    return b


# ---------------------------------------------------------------------------
# Programmatic Kinematic & Geometric Verification
# ---------------------------------------------------------------------------
def verify_and_compute_ratios(b: GearLayoutBuilder) -> dict:
    errors = []
    mesh_report = []

    # 1. Verify every meshing pair center distance, module match, plane match, helix opposition
    mesh_set = set()
    for a_id, b_id in b.meshes:
        ga, gb = b.gears[a_id], b.gears[b_id]
        mesh_set.add((a_id, b_id))
        mesh_set.add((b_id, a_id))
        d_actual = math.hypot(ga.x - gb.x, ga.y - gb.y)
        d_target = nominal_center_distance(ga.teeth, gb.teeth, ga.module)
        err = abs(d_actual - d_target)

        if abs(ga.module - gb.module) > 1e-6:
            errors.append(f"Module mismatch: {a_id} ({ga.module}) vs {b_id} ({gb.module})")
        if ga.plane != gb.plane:
            errors.append(f"Plane mismatch: {a_id} (P{ga.plane}) vs {b_id} (P{gb.plane})")
        if err > 0.01:
            errors.append(f"Center distance error {err:.4f}mm: {a_id}-{b_id} (actual={d_actual:.3f}, target={d_target:.3f})")
        if ga.gear_type in ("herringbone", "helical") and gb.gear_type in ("herringbone", "helical"):
            if ga.helix_sign + gb.helix_sign != 0:
                errors.append(f"Helix hand mismatch: {a_id} ({ga.helix_sign}) vs {b_id} ({gb.helix_sign})")

        mesh_report.append({
            "gear_a": a_id,
            "gear_b": b_id,
            "plane": ga.plane,
            "module": ga.module,
            "z_a": ga.teeth,
            "z_b": gb.teeth,
            "target_cd_mm": round(d_target, 3),
            "actual_cd_mm": round(d_actual, 3),
            "error_mm": round(err, 5),
            "helix_pair": f"{ga.helix_sign:+d}/{gb.helix_sign:+d}",
        })

    # 2. Verify non-meshing same-plane clearances & board margins
    min_non_mesh_clearance = 999.0
    g_list = list(b.gears.values())
    for i, g in enumerate(g_list):
        if (g.x - g.r_outer < MARGIN - 0.1 or g.x + g.r_outer > BOARD_W - MARGIN + 0.1 or
                g.y - g.r_outer < MARGIN - 0.1 or g.y + g.r_outer > BOARD_H - MARGIN + 0.1):
            errors.append(f"Margin violation: {g.id} at ({g.x:.1f},{g.y:.1f}) r_out={g.r_outer:.1f}")
        for j in range(i + 1, len(g_list)):
            g2 = g_list[j]
            if g.plane != g2.plane:
                continue
            if (g.id, g2.id) in mesh_set:
                continue
            d = math.hypot(g.x - g2.x, g.y - g2.y)
            clr = d - (g.r_outer + g2.r_outer)
            if clr < min_non_mesh_clearance:
                min_non_mesh_clearance = clr
            if clr < MIN_CLEARANCE - 0.05:
                errors.append(f"Overlap/clearance {clr:.2f}mm between {g.id} and {g2.id} on Plane {g.plane}")

    # 3. Propagate exact signed speed ratios from motor pinions & check bipartiteness (no lockup!)
    adj = {gid: [] for gid in b.gears}
    for a_id, b_id in b.meshes:
        adj[a_id].append((b_id, "mesh"))
        adj[b_id].append((a_id, "mesh"))
    for a_id, b_id in b.coaxials:
        adj[a_id].append((b_id, "coaxial"))
        adj[b_id].append((a_id, "coaxial"))

    roots = {
        "M1_00_motor_pinion": 1.0,
        "M2_00_motor_pinion": 1.0,
        "M3_00_motor_pinion": 1.0,
        "M4_01_worm_wheel": 1.0 / 20.0,
    }
    visited = {}
    for root_id, r0 in roots.items():
        if root_id not in b.gears:
            continue
        q = deque([(root_id, r0)])
        visited[root_id] = r0
        b.gears[root_id].speed_ratio = round(r0, 5)
        while q:
            u, ru = q.popleft()
            gu = b.gears[u]
            for v, etype in adj[u]:
                gv = b.gears[v]
                if etype == "mesh":
                    rv = -ru * (gu.teeth / gv.teeth)
                else:
                    rv = ru
                if v in visited:
                    if abs(visited[v] - rv) > 1e-4:
                        errors.append(f"Kinematic lockup/ratio conflict at {v}: {visited[v]:.4f} vs {rv:.4f}")
                else:
                    visited[v] = rv
                    gv.speed_ratio = round(rv, 5)
                    q.append((v, rv))

    return {
        "total_gears": len(b.gears),
        "total_meshes": len(b.meshes),
        "total_coaxials": len(b.coaxials),
        "total_mechanisms": len(b.mechanisms),
        "max_cd_error_mm": round(max((m["error_mm"] for m in mesh_report), default=0.0), 5),
        "min_non_mesh_clearance_mm": round(min_non_mesh_clearance, 2),
        "errors": errors,
        "passed": len(errors) == 0,
        "meshes": mesh_report,
    }


# ---------------------------------------------------------------------------
# Visualization: Top-View Engineering Plot (SVG + PNG, Canonical Y-Down)
# ---------------------------------------------------------------------------
def plot_layout(b: GearLayoutBuilder, report: dict, out_dir: str):
    fig, ax = plt.subplots(figsize=(15.5, 10.5), dpi=160)
    ax.set_facecolor("#161513")
    fig.patch.set_facecolor("#100f0e")

    # Board outline & 15mm margin
    ax.add_patch(patches.Rectangle((0, 0), BOARD_W, BOARD_H, fill=False, edgecolor="#e2e8f0", linewidth=2.0))
    ax.add_patch(patches.Rectangle((MARGIN, MARGIN), BOARD_W - 2 * MARGIN, BOARD_H - 2 * MARGIN,
                                   fill=False, edgecolor="#4a5568", linewidth=0.9, linestyle="--"))

    # Draw keep-out reference overlays (faint dashed boxes/circles)
    for x0, y0, x1, y1, _, lbl in KEEP_OUT_RECTS:
        ax.add_patch(patches.Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="#e53e3e",
                                       edgecolor="#fc8181", alpha=0.10, linestyle=":", linewidth=1.0, zorder=0))
        ax.text(0.5 * (x0 + x1), y0 + 10, lbl, color="#feb2b2", fontsize=6.5, ha="center", va="top", alpha=0.75, zorder=1)
    for cx, cy, cr, _, lbl in KEEP_OUT_CIRCLES:
        ax.add_patch(patches.Circle((cx, cy), cr, facecolor="#4299e1", edgecolor="#90cdf4",
                                    alpha=0.12, linestyle=":", linewidth=1.0, zorder=0))
        ax.text(cx, cy, lbl, color="#bee3f8", fontsize=5.8, ha="center", va="center", alpha=0.8, zorder=1)

    plane_styles = {
        0: {"face": "#2d3748", "edge": "#90cdf4", "alpha": 0.65, "lw": 1.1},
        1: {"face": "#744210", "edge": "#f6e05e", "alpha": 0.78, "lw": 1.3},
        2: {"face": "#742a2a", "edge": "#fc8181", "alpha": 0.85, "lw": 1.5},
    }

    for pl in (0, 1, 2):
        for g in b.gears.values():
            if g.plane != pl:
                continue
            st = plane_styles[pl]
            fc = "#4a2525" if g.role == "jammed" else st["face"]
            ec = "#ff6b6b" if g.role == "motor_pinion" else ("#68d391" if g.role == "anchor" else st["edge"])
            ax.add_patch(patches.Circle((g.x, g.y), g.r_outer, facecolor=fc, edgecolor=ec,
                                        alpha=st["alpha"], linewidth=st["lw"], zorder=pl * 3 + 1))
            ax.add_patch(patches.Circle((g.x, g.y), g.r_pitch, facecolor="none", edgecolor="#cbd5e0",
                                        linestyle=":", linewidth=0.6, alpha=0.6, zorder=pl * 3 + 2))
            bore_r = 20.0 if g.bore_type == "trapped_eye_ring" else max(2.2, 0.5 * g.bore_dia)
            ax.add_patch(patches.Circle((g.x, g.y), bore_r, facecolor="#161513", edgecolor="#a0aec0",
                                        linewidth=0.7, zorder=pl * 3 + 2))
            lbl = f"{g.id.split('_')[0]}_{g.id.split('_')[1]}\nZ{g.teeth}"
            if g.role == "motor_pinion":
                lbl = f"MOTOR {g.train}\n{g.motor_type} Z{g.teeth}"
            elif g.role == "anchor":
                lbl = f"{g.id}\nZ{g.teeth} m{g.module}"
            ax.text(g.x, g.y, lbl, color="#f7fafc", fontsize=5.8 if g.role != "anchor" else 6.6,
                    fontweight="bold" if g.role in ("anchor", "motor_pinion") else "normal",
                    ha="center", va="center", zorder=pl * 3 + 3)

    for a_id, b_id in b.meshes:
        ga, gb = b.gears[a_id], b.gears[b_id]
        ax.plot([ga.x, gb.x], [ga.y, gb.y], color="#68d391", linewidth=1.0, alpha=0.75, zorder=12)

    for m in b.mechanisms:
        if m["type"] == "printable_chain":
            ax.plot([m["x1"], m["x2"]], [m["y1"], m["y2"]], color="#ed8936",
                    linewidth=3.0, linestyle="--", zorder=13)
        elif m["type"] == "escapement_anchor":
            ax.plot([m["x"], m["x"]], [m["y"] - 10, m["y"] + 20], color="#f687b3", linewidth=2.5, zorder=13)
            ax.scatter([m["x"]], [m["y"]], color="#f687b3", s=45, zorder=14)
        elif m["type"] == "worm_screw_and_bracket":
            ax.add_patch(patches.Rectangle((m["x"] - 8, m["y"] - 17), 16, 34,
                                           facecolor="#38b2ac", edgecolor="#e6fffa", alpha=0.85, zorder=13))
            ax.text(m["x"], m["y"] + 22, "MOTOR M4\n28BYJ WORM", color="#81e6d9", fontsize=6.2,
                    fontweight="bold", ha="center", va="top", zorder=14)
        elif m["type"] == "cam_tapper":
            ax.scatter([m["x"]], [m["y"]], color="#f6ad55", s=60, marker="D", zorder=14)
            ax.text(m["x"] + 16, m["y"] + 14, "CAM-TAPPER\n(Flesh P-b)", color="#fbd38d", fontsize=6.5,
                    fontweight="bold", ha="left", zorder=14)

    ax.set_xlim(-20, BOARD_W + 20)
    ax.set_ylim(BOARD_H + 25, -25)  # Canonical Y-down (origin top-left!)
    ax.set_aspect("equal")
    ax.set_xlabel("Board X (mm) — Canonical Origin Top-Left (Y-Down)", color="#e2e8f0", fontsize=10)
    ax.set_ylabel("Board Y (mm, Top -> Bottom)", color="#e2e8f0", fontsize=10)
    ax.tick_params(colors="#a0aec0")
    ax.grid(True, color="#2d3748", linestyle=":", linewidth=0.5, alpha=0.5)

    title = (
        f"HUMAN ON DISPLAY (W5+W23) — Reconciled 3-Plane Gear Field ({BOARD_W:.0f} x {BOARD_H:.0f} mm, Canonical Y-Down)\n"
        f"{report['total_gears']} Gears | {report['total_meshes']} Verified Meshes "
        f"(Max CD Error: {report['max_cd_error_mm']:.4f} mm) | "
        f"Min Clearance: {report['min_non_mesh_clearance_mm']:.2f} mm | "
        f"4x 28BYJ-48 Steppers + Heart Escapement"
    )
    ax.set_title(title, color="#f7fafc", fontsize=11.5, fontweight="bold", pad=12)

    legend_handles = [
        patches.Patch(facecolor="#2d3748", edgecolor="#90cdf4", label="Plane 0 — Deep (Z=1.5..8.5mm)"),
        patches.Patch(facecolor="#744210", edgecolor="#f6e05e", label="Plane 1 — Mid (Z=14.5..21.5mm)"),
        patches.Patch(facecolor="#742a2a", edgecolor="#fc8181", label="Plane 2 — Front (Z=26.5..31.5mm)"),
        patches.Patch(facecolor="#4a2525", edgecolor="#cbd5e0", label="Static / Flesh-Jammed (Broken Teeth)"),
        plt.Line2D([0], [0], color="#68d391", lw=1.5, label="Verified Involute Mesh (+0.15mm CD)"),
    ]
    ax.legend(handles=legend_handles, loc="lower left", facecolor="#1a202c",
              edgecolor="#4a5568", labelcolor="#e2e8f0", fontsize=8.2)

    plt.tight_layout()
    png_path = os.path.join(out_dir, "gear_layout_topview.png")
    svg_path = os.path.join(out_dir, "gear_layout_topview.svg")
    fig.savefig(png_path, dpi=180)
    fig.savefig(svg_path)
    plt.close(fig)
    return png_path, svg_path


def main():
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "layout")
    os.makedirs(out_dir, exist_ok=True)

    builder = build_layout()
    report = verify_and_compute_ratios(builder)

    print(f"Total gears placed:     {report['total_gears']}")
    print(f"Total verified meshes:  {report['total_meshes']}")
    print(f"Total coaxial transfers:{report['total_coaxials']}")
    print(f"Max CD error (mm):      {report['max_cd_error_mm']}")
    print(f"Min non-mesh clearance: {report['min_non_mesh_clearance_mm']} mm")
    print(f"Verification PASSED:    {report['passed']}")
    if report["errors"]:
        for e in report["errors"]:
            print("  ERROR:", e)

    payload = {
        "board_mm": {"width": BOARD_W, "height": BOARD_H, "origin": "top-left", "coord_sys": "Y-down"},
        "planes": PLANES,
        "backlash_mm": {
            "tooth_thinning_per_gear": 0.10,
            "center_distance_allowance": CENTER_DIST_ALLOWANCE_MM,
            "effective_mesh_backlash": 0.31,
        },
        "verification": report,
        "gears": [asdict(g) for g in builder.gears.values()],
        "coaxials": [{"lower": a, "upper": c} for a, c in builder.coaxials],
        "mechanisms": builder.mechanisms,
    }
    json_path = os.path.join(out_dir, "gear_layout.json")
    with open(json_path, "w") as f:
        json.dump(payload, f, indent=2)

    png_path, svg_path = plot_layout(builder, report, out_dir)
    print(f"Saved: {json_path}\nSaved: {png_path}\nSaved: {svg_path}")
    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
