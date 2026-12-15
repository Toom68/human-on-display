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
]

# Canonical Y-down circular keep-out zones (cx, cy, radius, planes_tuple, label)
KEEP_OUT_CIRCLES = [
    (370.0, 140.0, 32.0, (0, 1, 2), "Eye 0 Dominant"),
    (110.0, 470.0, 31.0, (0, 1, 2), "Eye 2 Crossed-Out"),
    (440.0, 330.0, 31.0, (0, 1, 2), "Eye 4 Hidden"),
    (430.0, 280.0, 34.0, (0, 1, 2), "W9 Bellows Crank A04"),
    (384.85, 280.0, 19.0, (0, 1, 2), "W9 Lung Motor Pinion A05"),
    (715.0, 290.0, 24.0, (2,),      "W11 Throat Valve"),
    (457.0, 580.0, 22.0, (0, 1, 2), "Radar Rd-03D"),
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
                   check_keepouts: bool = True) -> bool:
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
            if g.plane != plane:
                continue
            d = math.hypot(x - g.x, y - g.y)
            if d < (r_outer + g.r_outer + MIN_CLEARANCE):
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
        if not self._can_place(nx, ny, p.plane, r_out, ignore_ids={parent_id}, check_keepouts=check_keepouts):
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

    # W29 COMPRESSION ROOTS — TRAIN M1 SOUTH (diving behind Pipe Highway on Plane 0 -> bottom-left & bottom-center!)
    b.try_add_near_angle("M1_16_s_bridge1", "M1_05_p0_hub", 22, [85, 95, 75, 105],
                         notes="W29 south root diving behind Pipe Highway")
    b.try_add_near_angle("M1_17_s_bridge2", "M1_16_s_bridge1", 24, [115, 125, 105, 135],
                         notes="W29 south-west behind Pipe Highway")
    b.try_add_near_angle("M1_18_sw_mid1", "M1_17_s_bridge2", 22, [145, 155, 135, 165],
                         notes="W29 lower-left branch")
    b.try_add_near_angle("M1_19_sw_far_l", "M1_18_sw_mid1", 20, [175, 165, 185, 155],
                         notes="W29 left-edge reach behind CP-1 / Pipe Highway")
    b.try_add_near_angle("M1_20_sw_edge_l", "M1_19_sw_far_l", 18, [180, 170, 190, 160],
                         notes="W29 far-left edge pressure gear (~50mm from frame)")
    b.try_add_near_angle("M1_21_bl_drop1", "M1_18_sw_mid1", 24, [95, 105, 85, 115],
                         notes="W29 bottom-left drop")
    b.try_add_near_angle("M1_22_bl_drop2", "M1_21_bl_drop1", 22, [105, 115, 95, 125],
                         notes="W29 bottom-left deep edge")
    b.try_add_near_angle("M1_23_bl_corner", "M1_22_bl_drop2", 20, [160, 150, 170, 140],
                         notes="W29 bottom-left corner reach toward P-c")
    b.try_add_near_angle("M1_24_bl_east1", "M1_21_bl_drop1", 22, [15, 25, 5, 35],
                         notes="W29 bridging lower-left to lower-center")
    b.try_add_near_angle("M1_25_bc_low1", "M1_24_bl_east1", 24, [35, 45, 25, 55],
                         notes="W29 bottom-center under small lung")
    b.try_add_near_angle("M1_26_bc_low2", "M1_25_bc_low1", 22, [5, 15, -5, 25],
                         notes="W29 bottom-center edge reach")
    b.try_add_near_angle("M1_27_bc_low3", "M1_26_bc_low2", 20, [-15, -5, -25, 5],
                         notes="W29 bottom-center east toward radar")
    # Plane 1 coaxial accents in bottom-left for 2-plane overlapping depth
    if "M1_21_bl_drop1" in b.gears:
        try:
            b.add_coaxial("M1_28_p1_bl1", "M1_21_bl_drop1", new_plane=1, module=2.0, teeth=16,
                          helix_sign=1, role="compound_upper", notes="W29 Plane 1 lower-left accent")
            b.try_add_near_angle("M1_29_p1_bl2", "M1_28_p1_bl1", 22, [20, 30, 10, 40])
            b.try_add_near_angle("M1_30_p1_bl3", "M1_29_p1_bl2", 18, [80, 90, 70, 100])
        except RuntimeError:
            pass

    # W29 COMPRESSION ROOTS — TRAIN M1 TOP-LEFT-MID (reaching within ~45mm of top edge)
    b.try_add_near_angle("M1_31_top_n1", "M1_08_ul_nw", 20, [-100, -90, -110, -80],
                         notes="W29 top-left-mid reach")
    b.try_add_near_angle("M1_32_top_n2", "M1_31_top_n1", 22, [-105, -95, -115, -85],
                         notes="W29 top edge above heart")
    b.try_add_near_angle("M1_33_top_n3", "M1_32_top_n2", 20, [-165, -155, -175, -145],
                         notes="W29 top edge west")
    b.try_add_near_angle("M1_34_top_n4", "M1_32_top_n2", 18, [-15, -5, -25, 5],
                         notes="W29 top edge east toward dominant eye")

    # W29 MECHANISM: Inline Capillary Needle Valve (lower-left capillary regulation)
    b.mechanisms.append({
        "id": "MECH_needle_valve",
        "type": "needle_valve",
        "x": 225.0, "y": 542.0, "plane": 2,
        "paired_with": "M1_22_bl_drop2",
        "notes": "W29 printable inline capillary needle valve on lower-left 4mm silicone return branch"
    })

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

    # W29 COMPRESSION ROOTS — TRAIN M2 TOP-CENTER (reaching within ~45mm of top edge)
    b.try_add_near_angle("M2_15_top_n1", "M2_04_up_top", 20, [-90, -80, -100, -70],
                         notes="W29 top-center reach")
    b.try_add_near_angle("M2_16_top_n2", "M2_15_top_n1", 22, [-90, -80, -100, -70],
                         notes="W29 top-center edge gear")
    b.try_add_near_angle("M2_17_top_nw", "M2_16_top_n2", 20, [175, 165, 185, 155],
                         notes="W29 top-center-west above dominant eye")
    b.try_add_near_angle("M2_18_top_ne1", "M2_16_top_n2", 22, [5, 15, -5, 25],
                         notes="W29 top-center-east")
    b.try_add_near_angle("M2_19_top_ne2", "M2_18_top_ne1", 20, [10, 20, 0, 30],
                         notes="W29 top-center-east toward M3")
    # Plane 0 deep layer under top-center edge
    b.try_add_near_angle("M2_20_p0_n1", "M2_10_p0_top2", 20, [-95, -85, -105, -75],
                         notes="W29 Plane 0 top-center depth")
    b.try_add_near_angle("M2_21_p0_n2", "M2_20_p0_n1", 22, [-95, -85, -105, -75],
                         notes="W29 Plane 0 top edge")
    b.try_add_near_angle("M2_22_p0_ne", "M2_12_p0_top4", 22, [-75, -65, -85, -55],
                         notes="W29 Plane 0 upper-center-east")
    b.try_add_near_angle("M2_23_p0_ne2", "M2_22_p0_ne", 20, [-85, -75, -95, -65],
                         notes="W29 Plane 0 upper-center-east edge")

    # W29 MECHANISM: Heavy Spoked Flywheel (Upper Zone, Plane 2 coaxial on M2_18_top_ne1)
    fw_host = b.gears.get("M2_18_top_ne1") or b.gears["M2_15_top_n1"]
    b.mechanisms.append({
        "id": "MECH_flywheel",
        "type": "flywheel",
        "x": fw_host.x, "y": fw_host.y, "plane": 2,
        "paired_with": fw_host.id,
        "outer_radius": 31.0,
        "notes": f"W29 Ø62mm spoked industrial flywheel mounted coaxially on {fw_host.id} in upper-center zone"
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

    # W29 COMPRESSION ROOTS — TRAIN M3 TOP-RIGHT (reaching within ~45mm of top edge & crowding throat)
    b.try_add_near_angle("M3_19_tr_n1", "M3_07_c660_top", 22, [-85, -75, -95, -65],
                         notes="W29 upper-right north")
    b.try_add_near_angle("M3_20_tr_n2", "M3_19_tr_n1", 20, [-85, -75, -95, -65],
                         notes="W29 top-right edge (~50mm from frame)")
    b.try_add_near_angle("M3_21_tr_ne", "M3_20_tr_n2", 22, [5, 15, -5, 25],
                         notes="W29 top-right east toward throat")
    b.try_add_near_angle("M3_22_tr_far_e", "M3_21_tr_ne", 20, [10, 20, 0, 30],
                         notes="W29 crowding upper-right throat corner")
    b.try_add_near_angle("M3_23_p1_n1", "M3_12_p1_top2", 20, [-85, -75, -95, -65],
                         notes="W29 Plane 1 upper-right north")
    b.try_add_near_angle("M3_24_p1_n2", "M3_23_p1_n1", 18, [-60, -50, -70, -40],
                         notes="W29 Plane 1 upper-right top")

    # W29 COMPRESSION ROOTS — TRAIN M3 BOTTOM-CENTER-RIGHT -> Tumbling Counter!
    b.try_add_near_angle("M3_25_bcr_w1", "M3_17_south4", 22, [175, 165, 185, 155],
                         notes="W29 west into gap between small & big lung")
    b.try_add_near_angle("M3_26_bcr_w2", "M3_25_bcr_w1", 20, [160, 150, 170, 140],
                         notes="W29 lower-center-right mid")
    b.try_add_near_angle("M3_27_bcr_w3", "M3_26_bcr_w2", 22, [165, 155, 175, 145],
                         notes="W29 lower-center-right bridging toward small lung")
    b.try_add_near_angle("M3_28_bcr_s1", "M3_26_bcr_w2", 22, [95, 105, 85, 115],
                         notes="W29 bottom-center-right drop")
    b.try_add_near_angle("M3_29_counter_drv", "M3_28_bcr_s1", 20, [100, 110, 90, 120],
                         notes="W29 drives mechanical 3-digit tumbling counter pawl")
    b.try_add_near_angle("M3_30_bcr_se", "M3_29_counter_drv", 18, [10, 20, 0, 30],
                         notes="W29 bottom edge near chain run")

    g_cnt = b.gears.get("M3_29_counter_drv") or b.gears["M3_18_cam_drive"]
    b.mechanisms.append({
        "id": "MECH_tumbling_counter",
        "type": "tumbling_counter",
        "x": round(g_cnt.x - 18.0, 1), "y": round(min(556.0, g_cnt.y + 8.0), 1), "plane": 2,
        "paired_with": g_cnt.id,
        "notes": f"W29 3-digit mechanical tumbling counter indexed by pawl off {g_cnt.id}"
    })

    # W29 COMPRESSION ROOTS — TRAIN M3 LOWER-RIGHT CORNER (behind Pipe Highway -> right & bottom edge!)
    b.try_add_near_angle("M3_31_lr_e1", "M3_14_south1", 22, [35, 45, 25, 55],
                         notes="W29 southeast behind Pipe Highway")
    b.try_add_near_angle("M3_32_lr_e2", "M3_31_lr_e1", 24, [45, 55, 35, 65],
                         notes="W29 lower-right east behind pipe loop")
    b.try_add_near_angle("M3_33_lr_edge1", "M3_32_lr_e2", 22, [80, 90, 70, 100],
                         notes="W29 right-edge lower-right (~50mm from frame)")
    b.try_add_near_angle("M3_34_lr_edge2", "M3_33_lr_edge1", 20, [95, 105, 85, 115],
                         notes="W29 bottom-right corner reach behind chain")
    b.try_add_near_angle("M3_35_lr_edge3", "M3_34_lr_edge2", 18, [160, 150, 170, 140],
                         notes="W29 bottom-right corner west")
    b.try_add_near_angle("M3_36_lr_frame_e", "M3_33_lr_edge1", 18, [10, 20, 0, -10, 30],
                         notes="W29 right-edge frame pressure gear (~35mm from right frame)")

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
    # W29 COMPRESSION ROOTS — TRAIN M4 TOP-LEFT EDGE (crowding top-left & bridging toward heart/M1)
    b.try_add_near_angle("M4_06_tl_n1", "M4_03_p0_slow2", 18, [-140, -130, -150, -120],
                         notes="W29 top-left corner reach (~45mm from both edges)")
    b.try_add_near_angle("M4_07_tl_e1", "M4_04_p0_slow3", 22, [-25, -15, -35, -5],
                         notes="W29 upper-left eastward above heart")
    b.try_add_near_angle("M4_08_tl_e2", "M4_07_tl_e1", 20, [-15, -5, -25, 5],
                         notes="W29 upper-left eastward toward M1 top root")
    b.try_add_near_angle("M4_09_tl_e3", "M4_07_tl_e1", 18, [65, 75, 55, 85],
                         notes="W29 upper-left drop above ribcage")
    if "M4_07_tl_e1" in b.gears:
        try:
            b.add_coaxial("M4_10_p1_tl1", "M4_07_tl_e1", new_plane=1, module=2.0, teeth=16,
                          helix_sign=-1, role="compound_upper", notes="W29 Plane 1 upper-left accent")
            b.try_add_near_angle("M4_11_p1_tl2", "M4_10_p1_tl1", 20, [10, 20, 0, 30])
        except RuntimeError:
            pass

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
    # STATIC FLESH-JAMMED FOSSILS (ZERO floating orphans — every static gear is
    # crushed in flesh or half-buried under cover plates with stripped teeth!)
    # =========================================================================
    static_specs = [
        ("STATIC_01_jammed_flesh", 255.0, 395.0, 1, 2.0, 26, [2, 3, 4], "Jammed solid with P-d flesh + stripped teeth over Pipe Highway"),
        ("STATIC_02_jammed_right", 664.0, 234.0, 1, 2.0, 22, [7, 8, 9], "Jammed solid with flesh + stripped teeth beside M3"),
        ("STATIC_03_fossil_bl",     68.0, 558.0, 1, 2.0, 22, [1, 2, 3], "Crushed fossil gear inside P-c flesh pressing bottom-left frame edge"),
        ("STATIC_04_fossil_cp1",    62.0, 345.0, 1, 2.0, 24, [5, 6, 7], "Stalled broken-train fossil half-buried under CP-1 left edge"),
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
        elif m["type"] == "flywheel":
            ax.add_patch(patches.Circle((m["x"], m["y"]), m.get("outer_radius", 31.0),
                                        facecolor="none", edgecolor="#f6e05e", linewidth=2.6, linestyle="-", zorder=14))
            ax.text(m["x"], m["y"] - 35, "FLYWHEEL\n(Ø62 P2)", color="#fefcbf", fontsize=6.2,
                    fontweight="bold", ha="center", va="bottom", zorder=15)
        elif m["type"] == "needle_valve":
            ax.scatter([m["x"]], [m["y"]], color="#63b3ed", s=65, marker="s", zorder=14)
            ax.text(m["x"], m["y"] + 12, "NEEDLE VALVE", color="#bee3f8", fontsize=6.0,
                    fontweight="bold", ha="center", va="top", zorder=15)
        elif m["type"] == "tumbling_counter":
            ax.add_patch(patches.Rectangle((m["x"] - 24, m["y"] - 13), 48, 26,
                                           facecolor="#2c5282", edgecolor="#90cdf4", alpha=0.85, zorder=14))
            ax.text(m["x"], m["y"], "COUNTER\n000", color="#ebf8ff", fontsize=6.0,
                    fontweight="bold", ha="center", va="center", zorder=15)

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
