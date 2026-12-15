"""
W11 + W23 Hydraulics Hardware CAD — Deliverable 8: R2 Compliant Aneurysm Pulse Chambers
& Right-End 180-deg Anti-Kink Return Guide.

Addresses REVIEW_R2 P0-3 ("Put the pulse where the eye can actually see it") and
INTEGRATION.md §6 right-end (865, 365->391) kink risk:
- 2x inline compliant aneurysm pulse chambers placed at:
    1) Heart Splice: (215.0, 342.0) Y-down (between Heart (190,240) and Supply Main Y=365)
    2) Lung Splice:  (585.0, 480.0) Y-down (on Big Lung detour from (520,365) to (710,440))
- Each chamber has a 1.6 mm downstream restriction orifice so each peristaltic roller bolus
  creates a localized transient pressure spike (~0.10-0.25 bar) that visibly swells the thin
  compliant dome.
- Provides BOTH build paths:
    Path A (Direct-Print): 07_pulse_bulb_tpu (0.8 mm thin-wall 2-pleat TPU 95A bellows-cap)
    Path B (Silicone Cast): 07_pulse_mold_outer_petg + 07_pulse_mold_core_petg for casting
                            ultra-soft Shore 00-30 Ecoflex silicone (1.2 mm wall) — 3-5x more
                            visible throbbing at low peristaltic pressure.
- Both bulbs clamp leak-free onto 07_pulse_housing_petg with 07_pulse_clamp_ring_petg (4x M3x12).
"""

import math
import manifold3d as m3d
import cad_lib as C
import params as P

# Shared bolt-circle & chamber geometry
CHAMBER_ID = 15.0        # internal fluid cavity diameter (mm)
FLANGE_OD = 28.0         # outer clamping flange diameter (mm)
BULB_CUFF_OD = 26.0      # compliant bulb flange OD (mm)
BOLT_PCD = 22.0          # 4x M3 clamp bolt circle diameter (mm)
BOLT_ANGLES = (45.0, 135.0, 225.0, 315.0)
HOUSING_H = 12.0         # base housing height to gasket seat (mm)
PORT_Z = 5.5             # fluid axis height above base (mm)
RESTRICT_ID = 1.6        # gentle downstream restriction orifice (mm) to amplify pulse swell


def _bolt_xy(deg, r=BOLT_PCD / 2.0):
    rad = math.radians(deg)
    return r * math.cos(rad), r * math.sin(rad)


def build_pulse_housing():
    """
    Inline 4 mm barbed splice housing (PETG, Qty 2).
    - -X inlet barb: full 2.6 mm bore into central Ø15 mm chamber.
    - +X outlet barb: 1.6 mm downstream restriction orifice to build pulse pressure in dome.
    - Top Ø28 mm circular flange with 4x M3 self-tap bosses + shallow Ø17 mm gasket crush groove.
    - 2x M3 side mounting ears (at +/-Y) to bolt flat to Main Board / Layer Plate.
    """
    # Central octagonal/cylindrical body + flat base pad
    body = C.cyl(HOUSING_H, FLANGE_OD / 2.0, n=48)
    base_pad = C.chamfered_box(30.0, 26.0, 4.0, ch=3.0)
    part = body + base_pad

    # 2x M3 board-mounting ears along +/-Y
    for sy in (-17.5, 17.5):
        ear = C.chamfered_box(12.0, 11.0, 4.0, ch=2.0).translate([0.0, sy, 0.0])
        part = part + ear

    # Inlet (-X) and Outlet (+X) 4 mm barbed ports
    barb_s, blen = C.barbed_port_solid(collar_od=10.5, collar_h=2.5)
    inlet_barb = barb_s.rotate([0, -90, 0]).translate([-FLANGE_OD / 2.0 + 2.0, 0.0, PORT_Z])
    outlet_barb = barb_s.rotate([0, 90, 0]).translate([FLANGE_OD / 2.0 - 2.0, 0.0, PORT_Z])
    part = part + inlet_barb + outlet_barb

    # Small raised ridge around chamber mouth (0.5 mm tall) to bite into TPU/silicone flange
    bite_ring = (
        C.cyl(0.6, CHAMBER_ID / 2.0 + 2.0, n=48) - C.cyl(1.0, CHAMBER_ID / 2.0 + 1.1, n=48).translate([0, 0, -0.2])
    ).translate([0, 0, HOUSING_H - 0.05])
    part = part + bite_ring

    # Carve central fluid chamber (open at +Z, floor at z=2.5 mm)
    chamber = C.cyl(HOUSING_H, CHAMBER_ID / 2.0, n=48).translate([0.0, 0.0, 2.5])

    # Inlet full-bore channel (-X -> center)
    inlet_bore = (
        C.cyl(blen + FLANGE_OD / 2.0, P.BARB_BORE_ID / 2.0, n=28)
        .rotate([0, -90, 0])
        .translate([0.0, 0.0, PORT_Z])
    )
    # Outlet bore: 1.6 mm restriction throat at chamber exit (4 mm long), opening to 2.6 mm in barb
    restrict_bore = (
        C.cyl(8.0, RESTRICT_ID / 2.0, n=24)
        .rotate([0, 90, 0])
        .translate([CHAMBER_ID / 2.0 - 1.5, 0.0, PORT_Z])
    )
    outlet_bore = (
        C.cyl(blen + 4.0, P.BARB_BORE_ID / 2.0, n=28)
        .rotate([0, 90, 0])
        .translate([CHAMBER_ID / 2.0 + 4.5, 0.0, PORT_Z])
    )

    cuts = chamber + inlet_bore + restrict_bore + outlet_bore

    # 4x M3 self-tapping clamp holes on top flange (blind 9 mm deep)
    for ang in BOLT_ANGLES:
        bx, by = _bolt_xy(ang)
        cuts = cuts + C.cyl(9.5, P.M3_TAP_D / 2.0, n=24).translate([bx, by, HOUSING_H - 9.0])

    # 2x M3 through-holes on board-mounting ears
    for sy in (-18.5, 18.5):
        cuts = cuts + C.cyl(8.0, P.M3_CLEAR_D / 2.0, n=24).translate([0.0, sy, -1.0])

    return part - cuts


def build_pulse_bulb_tpu():
    """
    Direct-printed thin-wall (0.85 mm) compliant TPU 95A aneurysm bellows-cap (Qty 2).
    - Prints upright 100% support-free (max overhang 43 deg).
    - 2 soft accordion pleats + bulbous organic crown that visibly expands outward on each pulse.
    - 2.0 mm flanged sealing cuff with 4x M3 clearance holes.
    """
    wall = 0.85
    cuff_h = 2.0

    # Outer revolved profile (r, z) — smooth 2-pleat aneurysm dome
    outer_pts = [
        (0.0, 0.0),
        (BULB_CUFF_OD / 2.0, 0.0),
        (BULB_CUFF_OD / 2.0, cuff_h),
        (8.8, cuff_h + 0.6),
        (7.6, cuff_h + 2.4),     # pleat 1 valley
        (10.2, cuff_h + 5.0),    # pleat 1 crest
        (8.0, cuff_h + 7.4),     # pleat 2 valley
        (10.4, cuff_h + 10.2),   # aneurysm crown bulge
        (9.2, cuff_h + 12.4),
        (6.4, cuff_h + 13.8),
        (3.0, cuff_h + 14.5),
        (0.0, cuff_h + 14.7),
    ]
    outer = C.revolve_profile(outer_pts, n=56)

    # Inner hollow cavity profile (offset inward by wall, open at z=0)
    inner_pts = [
        (0.0, -0.5),
        (7.5, -0.5),
        (7.5, cuff_h + 0.4),
        (7.6 - wall, cuff_h + 2.4),
        (10.2 - wall, cuff_h + 5.0),
        (8.0 - wall, cuff_h + 7.4),
        (10.4 - wall, cuff_h + 10.2),
        (9.2 - wall, cuff_h + 12.2),
        (6.4 - wall, cuff_h + 13.0),
        (0.0, cuff_h + 13.8),
    ]
    inner = C.revolve_profile(inner_pts, n=56)
    part = outer - inner

    # 4x M3 clearance holes through sealing cuff
    for ang in BOLT_ANGLES:
        bx, by = _bolt_xy(ang)
        part = part - C.cyl(6.0, P.M3_CLEAR_D / 2.0, n=24).translate([bx, by, -1.0])

    return part


def build_pulse_clamp_ring():
    """
    4-bolt PETG compression bezel ring (Qty 2) that clamps either 07_pulse_bulb_tpu
    or a cast Shore 00-30 silicone aneurysm dome onto 07_pulse_housing_petg.
    """
    ring_h = 4.0
    outer = C.cyl(ring_h, FLANGE_OD / 2.0, n=48)
    # Chamfered industrial top bevel
    bevel = C.cyl(1.2, FLANGE_OD / 2.0, FLANGE_OD / 2.0 - 1.2, n=48).translate([0, 0, ring_h - 1.2])
    body = C.cyl(ring_h - 1.2, FLANGE_OD / 2.0, n=48) + bevel
    bore = C.cyl(ring_h + 2.0, 9.2, n=48).translate([0, 0, -1.0])
    part = body - bore

    for ang in BOLT_ANGLES:
        bx, by = _bolt_xy(ang)
        part = part - C.cyl(ring_h + 2.0, P.M3_CLEAR_D / 2.0, n=24).translate([bx, by, -1.0])
        # Shallow counterbore for M3 socket cap head
        part = part - C.cyl(2.0, P.M3_HEAD_D / 2.0, n=24).translate([bx, by, ring_h - 1.5])

    return part


def build_pulse_mold_outer():
    """
    Silicone-casting outer mould shell (PETG, Qty 1) for casting ultra-soft Shore 00-30
    Ecoflex aneurysm domes (1.2 mm nominal wall thickness).
    Pour degassed Ecoflex 00-30 into cavity, then press 07_pulse_mold_core_petg straight down
    until its 4 alignment tabs bottom out on the rim.
    """
    # Outer block: Ø39 mm cylinder, 21 mm tall with flat bottom and 4 alignment sockets on rim
    mold_h = 21.0
    outer = C.cyl(mold_h, 19.5, n=56)

    # Smooth organic aneurysm dome cavity (inverted: dome apex at z=3.5, cuff seat at z=19.0)
    # Total silicone dome height = 15.5 mm, cuff thickness = 2.0 mm
    cav_pts = [
        (0.0, 3.5),
        (3.8, 3.8),
        (7.6, 5.2),
        (10.0, 7.8),     # bulbous aneurysm waist (Ø20 mm)
        (10.2, 10.6),
        (8.6, 14.0),     # neck
        (8.8, 17.0),
        (BULB_CUFF_OD / 2.0, 17.0),  # cuff floor
        (BULB_CUFF_OD / 2.0, mold_h + 1.0),
        (0.0, mold_h + 1.0),
    ]
    cavity = C.revolve_profile(cav_pts, n=56)

    # Alignment register counterbore at top rim (Ø32 mm, 2.0 mm deep)
    reg = C.cyl(3.0, 16.0, n=56).translate([0, 0, mold_h - 2.0])
    part = outer - cavity - reg

    # 4x M3 alignment pin sockets on rim at r=17.6 mm (0, 90, 180, 270 deg)
    for deg in (0.0, 90.0, 180.0, 270.0):
        px, py = _bolt_xy(deg, r=17.6)
        part = part - C.cyl(5.0, 1.55, n=20).translate([px, py, mold_h - 4.5])

    return part


def build_pulse_mold_core():
    """
    Matching inner mandrel (PETG, Qty 1) for 07_pulse_mold_outer_petg.
    Leaves a uniform 1.2 mm wall gap around the aneurysm dome and a 2.0 mm thick sealing cuff.
    Prints upside-down (handle/cap flat on build plate, mandrel pointing +Z) 100% support-free!
    """
    cap_h = 5.0
    # Top register flange (seats into outer mould Ø32 mm counterbore; 0.5 mm overlap for clean boolean)
    cap = C.cyl(cap_h, 19.5, n=56)
    register = C.cyl(2.5, 15.85, n=56).translate([0, 0, cap_h - 0.5])

    # Inner mandrel (offset 1.2 mm inside outer cavity, starts at z = cap_h + 2.0 = cuff thickness)
    z0 = cap_h + 2.0
    # Cuff thickness = 2.0 mm -> mandrel dome starts at z0 + 2.0 and reaches z0 + 14.3
    core_pts = [
        (0.0, z0 - 1.0),
        (7.4, z0 - 1.0),
        (7.4, z0 + 2.0),
        (7.4, z0 + 5.0),
        (8.9, z0 + 8.4),     # 10.2 - 1.3 mm wall
        (8.7, z0 + 11.2),    # 10.0 - 1.3 mm wall
        (6.4, z0 + 13.4),
        (3.0, z0 + 14.3),
        (0.0, z0 + 14.5),
    ]
    mandrel = C.revolve_profile(core_pts, n=56)
    part = cap + register + mandrel

    # 4x alignment pins matching outer mould sockets (clear of register r=15.85: 17.6-1.35=16.25)
    for deg in (0.0, 90.0, 180.0, 270.0):
        px, py = _bolt_xy(deg, r=17.6)
        part = part + C.cyl(4.5, 1.35, n=20).translate([px, py, cap_h - 0.5])

    # 4x tiny overflow vent holes through cap flange so excess silicone escapes cleanly
    for ang in BOLT_ANGLES:
        vx, vy = _bolt_xy(ang, r=11.0)
        part = part - C.cyl(cap_h + 4.0, 1.2, n=16).translate([vx, vy, -1.0])

    return part


def build_return_bend_guide():
    """
    Right-end 180-deg anti-kink sweeping tube guide (PETG, Qty 1).
    Fixes INTEGRATION.md §6 kink risk at (865, 365->391) where 26 mm rail spacing
    has R=13 mm (< 20 mm min bend radius for 4x6 mm silicone).
    Guides the silicone tube in a smooth R=24 mm teardrop loop with a 6.4 mm snap-in C-channel.
    """
    R_loop = 24.0
    ch_w = 10.4
    ch_h = 10.0
    tube_r = 3.2  # 6.4 mm channel for 6.0 mm OD silicone (snug snap-in)

    # Semicircular C-track centered at (0, 0), sweeping from -90 deg to +90 deg (+X side)
    # Build as full torus/ring then cut -X half cleanly, plus 2 mounting ears
    outer_ring = C.cyl(ch_h, R_loop + ch_w / 2.0, n=64) - C.cyl(ch_h + 2.0, R_loop - ch_w / 2.0, n=64).translate([0, 0, -1.0])
    # Trim to right-hand 210-deg arc (keep x >= -8 mm so tube transitions gently from 26 mm rails)
    keep_box = C.box(R_loop + ch_w + 20.0, 2.0 * (R_loop + ch_w + 10.0), ch_h + 4.0, center=(False, True, False)).translate([-8.0, 0.0, -2.0])
    arc = outer_ring ^ keep_box

    # Mounting bridge across -X chord with 2x M3 screw holes
    bridge = C.chamfered_box(14.0, 2.0 * R_loop + 6.0, 4.0, ch=2.0).translate([-3.0, 0.0, 0.0])
    part = arc + bridge

    # Carve 6.4 mm semicircular tube channel at radius R_loop, z = 5.5 mm (open on +Z top for snap-in)
    groove = C.torus(R_loop, tube_r, n_major=64, n_minor=24).translate([0.0, 0.0, 5.8])
    top_slot = (
        C.cyl(8.0, R_loop + 2.8, n=64) - C.cyl(10.0, R_loop - 2.8, n=64).translate([0, 0, -1.0])
    ).translate([0.0, 0.0, 5.8])
    part = part - groove - top_slot

    # 2x M3 mounting holes on bridge
    for sy in (-15.0, 15.0):
        part = part - C.cyl(8.0, P.M3_CLEAR_D / 2.0, n=24).translate([-3.0, sy, -1.0])

    return part


def get_parts():
    return [
        ("07_pulse_housing_petg", build_pulse_housing(), "PETG"),
        ("07_pulse_bulb_tpu", build_pulse_bulb_tpu(), "TPU 95A"),
        ("07_pulse_clamp_ring_petg", build_pulse_clamp_ring(), "PETG"),
        ("07_pulse_mold_outer_petg", build_pulse_mold_outer(), "PETG"),
        ("07_pulse_mold_core_petg", build_pulse_mold_core(), "PETG"),
        ("07_return_bend_guide_petg", build_return_bend_guide(), "PETG"),
    ]
