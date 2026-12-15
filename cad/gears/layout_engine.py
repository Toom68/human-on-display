#!/usr/bin/env python3
"""
Gear Field Layout Engine & Programmatic Mesh Verifier
Project: HUMAN ON DISPLAY (Worker W5 — Gear System)

Places ~60 gears across the 914 x 610 mm landscape board (origin bottom-left)
in 3 depth planes (Plane 0: Z=8mm, Plane 1: Z=18mm, Plane 2: Z=27mm):
  - Respects all anchor positions verbatim
  - Enforces exact meshing center distances: a = (z1 + z2)*m/2 + 0.15 mm
  - Enforces non-meshing same-plane clearance >= 1.5 mm
  - Enforces board margin >= 15 mm
  - Enforces bipartite (lockup-free) active gear trains with alternating
    opposite-hand herringbone helix angles (+20 deg / -20 deg)
  - Places all small mechanisms (escapement, cam-tapper, worm set, chain run,
    disengaged voice pulley) and static flesh-jammed broken-tooth gears
  - Exports:
      layout/gear_layout.json
      layout/gear_layout_topview.svg
      layout/gear_layout_topview.png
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

# Depth planes (mm from front face of backing board)
PLANES = {
    0: {"name": "Deep",  "z_base": 4.0,  "thickness": 7.0, "color": "#4a5568"},
    1: {"name": "Mid",   "z_base": 14.0, "thickness": 7.0, "color": "#b7791f"},
    2: {"name": "Front", "z_base": 24.0, "thickness": 5.0, "color": "#c53030"},
}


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
    bore_type: str = "round"         # round | d_shaft | trapped_eye_ring
    bore_dia: float = 4.2
    motor_type: str | None = None    # N20 | JGA25 | None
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


def circle_intersections(x1, y1, r1, x2, y2, r2):
    """Return list of (x, y) intersection points of two circles."""
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    if d < 1e-6 or d > r1 + r2 or d < abs(r1 - r2):
        return []
    a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
    h_sq = max(r1 * r1 - a * a, 0.0)
    h = math.sqrt(h_sq)
    xm = x1 + a * dx / d
    ym = y1 + a * dy / d
    rx = -dy * (h / d)
    ry = dx * (h / d)
    return [(xm + rx, ym + ry), (xm - rx, ym - ry)]


class GearLayoutBuilder:
    def __init__(self):
        self.gears: dict[str, GearNode] = {}
        self.meshes: list[tuple[str, str]] = []       # same-plane meshing edges
        self.coaxials: list[tuple[str, str]] = []     # cross-plane coaxial shafts
        self.mechanisms: list[dict] = []              # non-gear mechanism placements

    def _can_place(self, x: float, y: float, plane: int, r_outer: float,
                   ignore_ids: set[str] | None = None, margin: float = MARGIN) -> bool:
        ignore = ignore_ids or set()
        if x - r_outer < margin or x + r_outer > BOARD_W - margin:
            return False
        if y - r_outer < margin or y + r_outer > BOARD_H - margin:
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
                raise RuntimeError(f"Collision placing {node.id} at ({node.x:.1f}, {node.y:.1f}) plane {node.plane}")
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
        if not self._can_place(nx, ny, p.plane, r_out, ignore_ids={parent_id}):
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
    ) -> GearNode:
        p = self.gears[parent_id]
        r_out = 0.5 * module * teeth + module
        if not self._can_place(p.x, p.y, new_plane, r_out):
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
        # Try preferred angles first, then sweep +/- 180 deg in 10-deg steps around first preferred angle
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
    # TRAIN M1: Primary Drive (25mm JGA25-370, 4mm D-shaft)
    # Anchors: Big drive gear at (300, 430) m=2.5 + dense cluster around (190, 360)
    # =========================================================================
    g_big = b.add_gear(GearNode(
        id="M1_01_big_drive", x=300.0, y=430.0, plane=1,
        module=2.5, teeth=32, gear_type="herringbone", helix_sign=1,
        thickness=8.0, train="M1", role="anchor", bore_dia=5.2,
        notes="ANCHOR: Big drive gear at (300,430) module 2.5"
    ))
    # Motor M1 pinion meshing with big drive gear on Plane 1
    b.add_meshed(
        "M1_00_motor_pinion", "M1_01_big_drive", teeth=12, angle_deg=72.0,
        role="motor_pinion", bore_type="d_shaft", bore_dia=4.1, motor_type="JGA25",
        notes="MOTOR M1: JGA25-370 12V 30RPM (4mm D-shaft, m=2.5 z=12)"
    )
    # Additional m=2.5 heavy gears off big drive
    b.add_meshed("M1_02_heavy_upper", "M1_01_big_drive", teeth=20, angle_deg=140.0,
                 notes="m=2.5 heavy transfer toward upper-left")
    b.add_meshed("M1_03_heavy_top", "M1_02_heavy_upper", teeth=16, angle_deg=60.0,
                 notes="m=2.5 upper-mid visual gear")
    b.add_meshed("M1_04_heavy_left", "M1_02_heavy_upper", teeth=24, angle_deg=205.0,
                 notes="m=2.5 bridging into (190,360) zone")

    # Coaxial step-down from M1_04_heavy_left (Plane 1) -> Plane 0 (m=2.0) to feed dense (190,360) cluster
    b.add_coaxial("M1_05_p0_hub", "M1_04_heavy_left", new_plane=0, module=2.0, teeth=18,
                  helix_sign=1, role="compound_lower",
                  notes="Coaxial transfer Plane 1 -> Plane 0 (m=2.0)")

    # Dense cluster around (190, 360) on Plane 0 & Plane 1
    g = b.try_add_near_angle("M1_06_c190_core", "M1_05_p0_hub", 24, [-75, -90, -60, -105],
                             notes="Dense cluster core near (190,360)")
    b.try_add_near_angle("M1_07_c190_w", "M1_06_c190_core", 18, [165, 180, 150, 195])
    b.try_add_near_angle("M1_08_c190_sw", "M1_07_c190_w", 22, [-110, -125, -95, -140])
    b.try_add_near_angle("M1_09_c190_s", "M1_06_c190_core", 20, [-85, -100, -70, -115])
    b.try_add_near_angle("M1_10_c190_se", "M1_09_c190_s", 16, [-30, -45, -15, -60])
    b.try_add_near_angle("M1_11_c190_nw", "M1_05_p0_hub", 22, [135, 150, 120, 165])
    b.try_add_near_angle("M1_12_ul_corner", "M1_11_c190_nw", 16, [175, 160, 190, 145])
    b.try_add_near_angle("M1_13_top_left", "M1_11_c190_nw", 20, [55, 70, 40, 85])

    # Coaxial pop-up to Plane 2 (front accent gears in the (190,360) cluster)
    b.add_coaxial("M1_14_p2_accent1", "M1_06_c190_core", new_plane=2, module=2.0, teeth=14,
                  helix_sign=-1, role="compound_upper", notes="Plane 2 front accent in (190,360) cluster")
    b.try_add_near_angle("M1_15_p2_accent2", "M1_14_p2_accent1", 18, [20, 35, 5, 50, -15])

    # =========================================================================
    # HEART-PULSE RATCHET / ESCAPEMENT ANCHOR at (280, 310)
    # =========================================================================
    b.add_gear(GearNode(
        id="HEART_01_escapement", x=280.0, y=310.0, plane=2,
        module=2.0, teeth=15, gear_type="escape_wheel", helix_sign=0,
        thickness=6.0, train="HEART", role="anchor", bore_dia=4.2,
        notes="ANCHOR: Heart-pulse ratchet/escapement wheel at (280,310)"
    ))
    b.mechanisms.append({
        "id": "MECH_escapement_anchor",
        "type": "escapement_anchor",
        "x": 280.0, "y": 341.0, "plane": 2,
        "paired_with": "HEART_01_escapement",
        "notes": "Anchor pallet fork pivoted 31mm above escape wheel; ticked by heart-pulse servo"
    })

    # =========================================================================
    # TRAIN M2: Lung Bellows Crank (430,330) + Trapped-Eye Gear (505,360)
    #           + Dense Cluster around (560, 280) + Cam-Tapper + Chain Drive
    # =========================================================================
    g_crank = b.add_gear(GearNode(
        id="M2_01_bellows_crank", x=430.0, y=330.0, plane=1,
        module=2.0, teeth=30, gear_type="herringbone", helix_sign=1,
        thickness=7.0, train="M2", role="anchor", bore_dia=5.2, crank_pin=True,
        notes="ANCHOR: Bellows crank gear at (430,330) with r=16mm eccentric crank pin"
    ))
    # Motor M2 pinion meshing with bellows crank gear
    b.add_meshed(
        "M2_00_motor_pinion", "M2_01_bellows_crank", teeth=14, angle_deg=-130.0,
        role="motor_pinion", bore_type="d_shaft", bore_dia=4.1, motor_type="JGA25",
        notes="MOTOR M2: JGA25-370 12V 20RPM (4mm D-shaft, m=2.0 z=14)"
    )

    # ANCHOR: Trapped-eye gear at (505, 360), r~32mm (m=2.0, z=32 -> rp=32.0mm)
    g_trap = b.add_gear(GearNode(
        id="M2_02_trapped_eye", x=505.0, y=360.0, plane=1,
        module=2.0, teeth=32, gear_type="herringbone", helix_sign=1,
        thickness=7.0, train="M2", role="anchor", bore_type="trapped_eye_ring", bore_dia=42.0,
        notes="ANCHOR: Trapped-eye hollow ring gear at (505,360), rp=32.0mm"
    ))

    # Exact 2-circle intersection idler bridging bellows crank (430,330) and trapped eye (505,360)!
    z_bridge = 16
    r1 = nominal_center_distance(g_crank.teeth, z_bridge, 2.0)  # 46.15
    r2 = nominal_center_distance(g_trap.teeth, z_bridge, 2.0)   # 48.15
    pts_int = circle_intersections(g_crank.x, g_crank.y, r1, g_trap.x, g_trap.y, r2)
    # Pick upper intersection (higher y) so it clears below
    pts_int.sort(key=lambda p: p[1], reverse=True)
    bx, by = pts_int[0]
    g_bridge = GearNode(
        id="M2_03_bridge_idler", x=round(bx, 4), y=round(by, 4), plane=1,
        module=2.0, teeth=z_bridge, gear_type="herringbone", helix_sign=-1,
        thickness=7.0, train="M2", role="idler", bore_dia=4.2,
        notes="Exact 2-circle bridge idler coupling bellows crank to trapped-eye gear"
    )
    if not b._can_place(g_bridge.x, g_bridge.y, g_bridge.plane, g_bridge.r_outer,
                        ignore_ids={"M2_01_bellows_crank", "M2_02_trapped_eye"}):
        bx, by = pts_int[1]
        g_bridge.x, g_bridge.y = round(bx, 4), round(by, 4)
    b.add_gear(g_bridge, force=True)
    b.meshes.append(("M2_01_bellows_crank", "M2_03_bridge_idler"))
    b.meshes.append(("M2_03_bridge_idler", "M2_02_trapped_eye"))

    # Expand M2 into dense cluster around (560, 280) on Plane 1 and Plane 0
    b.try_add_near_angle("M2_04_c560_top", "M2_02_trapped_eye", 20, [-55, -65, -45, -75],
                         notes="Enters (560,280) dense cluster")
    b.try_add_near_angle("M2_05_c560_core", "M2_04_c560_top", 26, [-90, -105, -75, -120],
                         notes="Core gear at (560,280) cluster")
    b.try_add_near_angle("M2_06_c560_w", "M2_05_c560_core", 18, [170, 185, 155, 200])
    b.try_add_near_angle("M2_07_c560_e", "M2_05_c560_core", 22, [-10, 5, -25, 20])
    b.try_add_near_angle("M2_08_c560_s", "M2_05_c560_core", 20, [-90, -105, -75, -120])
    b.try_add_near_angle("M2_09_c560_se", "M2_07_c560_e", 18, [-85, -100, -70, -115])
    # Reach down toward cam-tapper at (655, 110)
    b.try_add_near_angle("M2_10_cam_drive", "M2_09_c560_se", 24, [-75, -90, -60, -105],
                         notes="Drives coaxial cam-tapper lobe on Plane 2")

    # Coaxial cam-tapper on Plane 2 mounted on M2_10_cam_drive shaft
    g_cam_drv = b.gears["M2_10_cam_drive"]
    b.mechanisms.append({
        "id": "MECH_cam_tapper",
        "type": "cam_tapper",
        "x": g_cam_drv.x, "y": g_cam_drv.y, "plane": 2,
        "paired_with": "M2_10_cam_drive",
        "notes": "2-lobe snail drop cam + pivoted rocker hammer tapping flesh patch"
    })

    # Coaxial transfer to Plane 0 under (560, 280) cluster for deep multi-plane richness
    b.add_coaxial("M2_11_p0_deep1", "M2_05_c560_core", new_plane=0, module=2.0, teeth=18,
                  helix_sign=1, role="compound_lower", notes="Deep Plane 0 cluster under (560,280)")
    b.try_add_near_angle("M2_12_p0_deep2", "M2_11_p0_deep1", 28, [-140, -155, -125, -170])
    b.try_add_near_angle("M2_13_p0_deep3", "M2_12_p0_deep2", 22, [-75, -90, -60, -105])
    b.try_add_near_angle("M2_14_p0_deep4", "M2_11_p0_deep1", 24, [35, 50, 20, 65])

    # Leftward Plane 1 extension from M2_01_bellows_crank toward lower-center
    b.try_add_near_angle("M2_16_mid_low", "M2_01_bellows_crank", 22, [-70, -85, -55, -100])
    b.try_add_near_angle("M2_17_low_center", "M2_16_mid_low", 18, [-110, -125, -95, -140])

    # Coaxial front accent on Plane 2 over M2_04_c560_top
    b.add_coaxial("M2_18_p2_front", "M2_04_c560_top", new_plane=2, module=2.0, teeth=14,
                  helix_sign=1, role="compound_upper")

    # =========================================================================
    # TRAIN M3: Right-Upper Cluster around (660, 410) + REV4 Occluder (795, 330)
    # =========================================================================
    # ANCHOR: Occluding wide-tooth gear at (795, 330)
    # Rear integral spur drive ring sits on Plane 1 (m=2.0, z=24, rp=24mm);
    # Front 5-tooth thin paddle disc sits on Plane 2 (r_outer=42mm).
    g_occ = b.add_gear(GearNode(
        id="M3_01_rev4_occluder", x=795.0, y=330.0, plane=1,
        module=2.0, teeth=24, gear_type="occluder", helix_sign=0,
        thickness=8.0, train="M3", role="anchor", bore_dia=4.2,
        notes="ANCHOR: REV4 wide-tooth occluding gear at (795,330), 5 wide teeth r=42mm + integral z=24 spur ring"
    ))
    # Spur driver meshing directly with M3_01_rev4_occluder's rear z=24 spur ring
    b.add_meshed(
        "M3_02_occ_driver", "M3_01_rev4_occluder", teeth=14, angle_deg=142.0,
        gear_type="spur", notes="Spur pinion meshing with REV4 occluder rear ring"
    )
    # Coaxial herringbone gear on Plane 0 behind M3_02_occ_driver to connect to the quiet herringbone M3 cluster!
    b.add_coaxial(
        "M3_03_p0_bridge", "M3_02_occ_driver", new_plane=0, module=2.0, teeth=22,
        gear_type="herringbone", helix_sign=1, role="compound_lower",
        notes="Coaxial bridge from REV4 spur pinion to quiet herringbone Plane 0 cluster"
    )
    # Grow dense cluster around (660, 410) on Plane 0 and Plane 1
    b.try_add_near_angle("M3_04_c660_e", "M3_03_p0_bridge", 24, [155, 170, 140, 185],
                         notes="Enters (660,410) dense cluster")
    b.try_add_near_angle("M3_05_c660_core", "M3_04_c660_e", 26, [175, 160, 190, 145],
                         notes="Core gear at (660,410) cluster")
    # Motor M3 (N20 3mm D-shaft) driving M3_05_c660_core on Plane 0
    b.try_add_near_angle("M3_00_motor_pinion", "M3_05_c660_core", 12, [95, 110, 80, 125],
                         role="motor_pinion", bore_type="d_shaft", bore_dia=3.1, motor_type="N20",
                         notes="MOTOR M3: N20 12V 30RPM (3mm D-shaft, m=2.0 z=12)")
    b.try_add_near_angle("M3_06_c660_nw", "M3_05_c660_core", 20, [145, 130, 160, 115])
    b.try_add_near_angle("M3_07_c660_top", "M3_06_c660_nw", 22, [40, 55, 25, 70])
    b.try_add_near_angle("M3_08_c660_ne", "M3_04_c660_e", 20, [70, 85, 55, 100])
    b.try_add_near_angle("M3_09_ur_high", "M3_08_c660_ne", 18, [25, 40, 10, 55])
    b.try_add_near_angle("M3_10_c660_sw", "M3_05_c660_core", 18, [-135, -150, -120, -165])

    # Coaxial Plane 1 gears over (660, 410) cluster for 3-depth visual richness
    b.add_coaxial("M3_11_p1_top1", "M3_05_c660_core", new_plane=1, module=2.0, teeth=18,
                  helix_sign=-1, role="compound_upper", notes="Plane 1 upper layer in (660,410) cluster")
    b.try_add_near_angle("M3_12_p1_top2", "M3_11_p1_top1", 22, [100, 115, 85, 130])
    b.try_add_near_angle("M3_13_p1_top3", "M3_12_p1_top2", 16, [180, 165, 195, 150])

    # =========================================================================
    # TRAIN M4: Slow Worm Drive Cluster on Left Edge around (75, 310)
    # =========================================================================
    g_ww = b.add_gear(GearNode(
        id="M4_01_worm_wheel", x=75.0, y=310.0, plane=1,
        module=2.0, teeth=20, gear_type="worm_wheel", helix_sign=1,
        thickness=8.0, train="M4", role="anchor", bore_dia=4.2,
        notes="20:1 helical worm wheel driven by Motor M4 single-start worm screw"
    ))
    b.mechanisms.append({
        "id": "MECH_worm_drive",
        "type": "worm_screw_and_bracket",
        "x": 75.0 - 27.15, "y": 310.0, "plane": 1,
        "paired_with": "M4_01_worm_wheel",
        "notes": "MOTOR M4 (N20 3mm D-shaft) -> single-start worm screw (r_p=7.0mm, CD=27.15mm) in pillow-block bracket"
    })
    # Coaxial herringbone on Plane 0 behind worm wheel driving slow left-edge cluster
    b.add_coaxial("M4_02_p0_slow1", "M4_01_worm_wheel", new_plane=0, module=2.0, teeth=16,
                  helix_sign=1, role="compound_lower")
    b.try_add_near_angle("M4_03_p0_slow2", "M4_02_p0_slow1", 22, [-70, -85, -55, -100])
    b.try_add_near_angle("M4_04_p0_slow3", "M4_03_p0_slow2", 18, [-30, -45, -15, -60])
    b.try_add_near_angle("M4_05_p0_slow4", "M4_02_p0_slow1", 20, [75, 90, 60, 105])
    b.try_add_near_angle("M4_06_p0_slow5", "M4_05_p0_slow4", 16, [30, 45, 15, 60])

    # =========================================================================
    # CHAIN & SPROCKETS RUN (Bottom-right decorative/slow mechanism)
    # =========================================================================
    b.add_gear(GearNode(
        id="MECH_sprocket_L", x=665.0, y=58.0, plane=2,
        module=2.0, teeth=12, gear_type="sprocket", helix_sign=0,
        thickness=4.5, train="M2", role="mechanism", bore_dia=4.2,
        notes="12T roller-chain drive sprocket (pitch 8.0mm)"
    ))
    b.add_gear(GearNode(
        id="MECH_sprocket_R", x=801.0, y=68.0, plane=2,
        module=2.0, teeth=12, gear_type="sprocket", helix_sign=0,
        thickness=4.5, train="M2", role="mechanism", bore_dia=4.2,
        notes="12T roller-chain driven sprocket (CD=136.4mm, 46 links @ 8mm pitch)"
    ))
    b.mechanisms.append({
        "id": "MECH_chain_run",
        "type": "printable_chain",
        "x1": 665.0, "y1": 58.0, "x2": 801.0, "y2": 68.0, "plane": 2,
        "link_count": 46, "pitch_mm": 8.0,
        "notes": "Printable snap-together 8mm-pitch link chain run between sprockets"
    })

    # =========================================================================
    # THROAT DISENGAGED VOICE PULLEY (Upper-right, belt slipped off)
    # =========================================================================
    b.add_gear(GearNode(
        id="MECH_voice_pulley", x=855.0, y=435.0, plane=2,
        module=1.5, teeth=18, gear_type="pulley", helix_sign=0,
        thickness=9.7, train="STATIC", role="mechanism", bore_dia=4.2,
        notes="Disengaged HTD-3M throat voice pulley (drive belt hangs slack/slipped off)"
    ))

    # =========================================================================
    # SPARSE FIELD & STATIC FLESH-JAMMED GEARS (zero-cost texture + storytelling)
    # =========================================================================
    static_specs = [
        ("STATIC_01_jammed_flesh", 255.0, 215.0, 1, 2.0, 26, [2, 3, 4], "Jammed solid with flesh + stripped teeth"),
        ("STATIC_02_jammed_right", 720.0, 215.0, 1, 2.0, 22, [7, 8, 9], "Jammed solid with flesh + stripped teeth"),
        ("STATIC_03_deep_ll",      135.0, 95.0,  0, 2.0, 28, [], "Sparse lower-left deep static gear"),
        ("STATIC_04_deep_lc",      310.0, 75.0,  0, 2.0, 24, [], "Sparse lower-center deep static gear"),
        ("STATIC_05_deep_top",     455.0, 535.0, 0, 2.0, 26, [], "Sparse upper-center deep static gear"),
        ("STATIC_06_deep_ur",      845.0, 545.0, 0, 2.0, 22, [], "Sparse upper-right deep static gear"),
        ("STATIC_07_deep_lr",      855.0, 180.0, 0, 2.0, 24, [], "Sparse lower-right deep static gear"),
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
            # Slight nudge search if any anchor/cluster grew near it
            placed = False
            for dx in (0, 15, -15, 30, -30, 45, -45):
                for dy in (0, 15, -15, 30, -30, 45, -45):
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

    # Seed motor roots
    roots = {
        "M1_00_motor_pinion": 1.0,
        "M2_00_motor_pinion": 1.0,
        "M3_00_motor_pinion": 1.0,
        "M4_01_worm_wheel": 1.0 / 20.0,  # 20:1 worm reduction from Motor M4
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
# Visualization: Top-View Engineering Plot (SVG + PNG)
# ---------------------------------------------------------------------------
def plot_layout(b: GearLayoutBuilder, report: dict, out_dir: str):
    fig, ax = plt.subplots(figsize=(15.5, 10.5), dpi=160)
    ax.set_facecolor("#161513")
    fig.patch.set_facecolor("#100f0e")

    # Board outline & 15mm margin
    ax.add_patch(patches.Rectangle((0, 0), BOARD_W, BOARD_H, fill=False, edgecolor="#e2e8f0", linewidth=2.0))
    ax.add_patch(patches.Rectangle((MARGIN, MARGIN), BOARD_W - 2 * MARGIN, BOARD_H - 2 * MARGIN,
                                   fill=False, edgecolor="#4a5568", linewidth=0.9, linestyle="--"))

    # Draw gears sorted by plane (Plane 0 bottom -> Plane 2 top)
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
            # Outer circle
            ax.add_patch(patches.Circle((g.x, g.y), g.r_outer, facecolor=fc, edgecolor=ec,
                                        alpha=st["alpha"], linewidth=st["lw"], zorder=pl * 3 + 1))
            # Pitch circle (dashed)
            ax.add_patch(patches.Circle((g.x, g.y), g.r_pitch, facecolor="none", edgecolor="#cbd5e0",
                                        linestyle=":", linewidth=0.6, alpha=0.6, zorder=pl * 3 + 2))
            # Bore / trapped-eye cutout
            bore_r = 20.0 if g.bore_type == "trapped_eye_ring" else max(2.2, 0.5 * g.bore_dia)
            ax.add_patch(patches.Circle((g.x, g.y), bore_r, facecolor="#161513", edgecolor="#a0aec0",
                                        linewidth=0.7, zorder=pl * 3 + 2))
            # Label
            lbl = f"{g.id.split('_')[0]}_{g.id.split('_')[1]}\nZ{g.teeth}"
            if g.role == "motor_pinion":
                lbl = f"MOTOR {g.train}\n{g.motor_type} Z{g.teeth}"
            elif g.role == "anchor":
                lbl = f"{g.id}\nZ{g.teeth} m{g.module}"
            ax.text(g.x, g.y, lbl, color="#f7fafc", fontsize=5.8 if g.role != "anchor" else 6.6,
                    fontweight="bold" if g.role in ("anchor", "motor_pinion") else "normal",
                    ha="center", va="center", zorder=pl * 3 + 3)

    # Draw verified mesh connection lines
    for a_id, b_id in b.meshes:
        ga, gb = b.gears[a_id], b.gears[b_id]
        ax.plot([ga.x, gb.x], [ga.y, gb.y], color="#68d391", linewidth=1.0, alpha=0.75, zorder=12)

    # Draw chain run
    for m in b.mechanisms:
        if m["type"] == "printable_chain":
            ax.plot([m["x1"], m["x2"]], [m["y1"], m["y2"]], color="#ed8936",
                    linewidth=3.0, linestyle="--", zorder=13, label="Printable 8mm Chain Run")
        elif m["type"] == "escapement_anchor":
            ax.plot([m["x"], m["x"]], [m["y"] - 10, m["y"] + 20], color="#f687b3", linewidth=2.5, zorder=13)
            ax.scatter([m["x"]], [m["y"]], color="#f687b3", s=45, zorder=14)
        elif m["type"] == "worm_screw_and_bracket":
            ax.add_patch(patches.Rectangle((m["x"] - 8, m["y"] - 17), 16, 34,
                                           facecolor="#38b2ac", edgecolor="#e6fffa", alpha=0.85, zorder=13))
            ax.text(m["x"], m["y"] - 24, "MOTOR M4\nWORM", color="#81e6d9", fontsize=6.5,
                    fontweight="bold", ha="center", va="top", zorder=14)
        elif m["type"] == "cam_tapper":
            ax.scatter([m["x"]], [m["y"]], color="#f6ad55", s=60, marker="D", zorder=14)
            ax.text(m["x"] + 16, m["y"] - 14, "CAM-TAPPER", color="#fbd38d", fontsize=6.5,
                    fontweight="bold", ha="left", zorder=14)

    ax.set_xlim(-20, BOARD_W + 20)
    ax.set_ylim(-20, BOARD_H + 35)
    ax.set_aspect("equal")
    ax.set_xlabel("Board X (mm) — Origin Bottom-Left", color="#e2e8f0", fontsize=10)
    ax.set_ylabel("Board Y (mm)", color="#e2e8f0", fontsize=10)
    ax.tick_params(colors="#a0aec0")
    ax.grid(True, color="#2d3748", linestyle=":", linewidth=0.5, alpha=0.5)

    title = (
        f"HUMAN ON DISPLAY (W5) — Verified 3-Plane Gear Field Layout ({BOARD_W:.0f} x {BOARD_H:.0f} mm)\n"
        f"{report['total_gears']} Gears | {report['total_meshes']} Verified Meshes "
        f"(Max CD Error: {report['max_cd_error_mm']:.4f} mm) | "
        f"Min Clearance: {report['min_non_mesh_clearance_mm']:.2f} mm | "
        f"4 Motors + Heart Escapement"
    )
    ax.set_title(title, color="#f7fafc", fontsize=12, fontweight="bold", pad=12)

    # Legend
    legend_handles = [
        patches.Patch(facecolor="#2d3748", edgecolor="#90cdf4", label="Plane 0 — Deep (Z=4..11mm)"),
        patches.Patch(facecolor="#744210", edgecolor="#f6e05e", label="Plane 1 — Mid (Z=14..21mm)"),
        patches.Patch(facecolor="#742a2a", edgecolor="#fc8181", label="Plane 2 — Front (Z=24..29mm)"),
        patches.Patch(facecolor="#4a2525", edgecolor="#cbd5e0", label="Static / Flesh-Jammed (Broken Teeth)"),
        plt.Line2D([0], [0], color="#68d391", lw=1.5, label="Verified Involute Mesh (+0.15mm CD)"),
    ]
    ax.legend(handles=legend_handles, loc="upper right", facecolor="#1a202c",
              edgecolor="#4a5568", labelcolor="#e2e8f0", fontsize=8.5)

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

    # Save JSON layout
    payload = {
        "board_mm": {"width": BOARD_W, "height": BOARD_H, "origin": "bottom-left"},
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


if __name__ == "__main__":
    main()
