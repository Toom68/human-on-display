"""
Deliverable 7: Inline Soft-Silicone / Thin-Wall TPU 'Aneurysm' Pulse Chambers (W23 / R2 Fix)
Rigid 12 mm acrylic pipe mains look visually static even when fluid flows.
Mounting two small compliant inline pulse bulbs on the Supply Main splices:
  - Pulse Chamber 1 (Heart Splice): canonical (150, 365) Y-down, Z = 18..42 mm
  - Pulse Chamber 2 (Lung Splice):  canonical (575, 365) Y-down, Z = 18..42 mm
converts each peristaltic pump roller pulse into a visible organic swelling (~2-4 mm).

Includes:
  1. 07_pulse_housing_petg        (qty 2) — inline barbed manifold body + 4x M3 flange + board ears
  2. 07_pulse_clamp_ring_petg     (qty 2) — 4-bolt leak-tight clamping bezel with Ø20 mm viewing window
  3. 07_pulse_aneurysm_bellows_tpu (qty 2) — direct-printed thin-wall (0.8 mm) translucent TPU pulse bulb
  4. 07_pulse_silicone_mold_petg  (qty 1) — 2-part cast mold (cavity + core) for Ecoflex 00-30 silicone bulbs
"""

import math
import manifold3d as m3d
import params as P
import cad_lib as C


BOLT_R = 12.8   # 4x M3 clamp bolts on Ø25.6 mm bolt circle
FLANGE_R = 16.0
DOME_R = 9.5


def build_pulse_housing():
    """
    Inline barbed pressure-chamber body (PETG, qty 2).
    Fluid enters via -X 4 mm barb, fills the Ø19 mm pressure cavity directly beneath the flexible
    aneurysm dome, and exits via +X 4 mm barb into the organ splice vessel.
    """
    # Base cylindrical chamber body (Ø32 mm x 14 mm tall)
    body = C.cyl(14.0, FLANGE_R, n=48)
    # 2x M4 board-mounting ears along +/-Y
    ears = C.chamfered_box(16.0, 48.0, 4.5, ch=1.2)
    # Coaxial inline 4 mm barbed inlet (-X) and outlet (+X) at Z = 6.5 mm
    barb_s, blen = C.barbed_port_solid(collar_od=10.5, collar_h=2.0)
    b_in = barb_s.rotate([0, -90, 0]).translate([-FLANGE_R + 1.5, 0, 6.5])
    b_out = barb_s.rotate([0, 90, 0]).translate([FLANGE_R - 1.5, 0, 6.5])
    solid = body + ears + b_in + b_out

    # Internal Ø18 mm fluid pressure cavity (floor at Z=3.0 mm, open top at Z=14.0 mm)
    cav = C.cyl(13.0, DOME_R - 0.5, n=40).translate([0, 0, 3.0])
    # Shallow 0.6 mm sealing bead groove around Ø21.5 mm on top face to bite into TPU/silicone flange
    groove = (C.cyl(1.2, 11.2, n=40) - C.cyl(2.0, 10.2, n=40).translate([0, 0, -0.4])).translate([0, 0, 13.4])
    # Continuous coaxial fluid bore through both barbs and chamber at Z = 6.5 mm
    bore = C.cyl(2.0 * (FLANGE_R + blen) + 4.0, P.BARB_BORE_ID / 2.0, n=28).rotate([0, 90, 0]).translate(
        [-(FLANGE_R + blen + 2.0), 0, 6.5]
    )

    cuts = [cav, groove, bore]
    # 4x M3 tap/pilot holes on top flange (at 45, 135, 225, 315 deg so they clear barbs & ears)
    for deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(deg)
        cuts.append(C.cyl(11.0, P.M3_TAP_D / 2.0, n=20).translate([BOLT_R * math.cos(a), BOLT_R * math.sin(a), 4.0]))
    # 2x M4 board mounting holes in ears
    for sy in (-19.5, 19.5):
        cuts.append(C.cyl(10.0, P.M4_CLEAR_D / 2.0, n=24).translate([0, sy, -1.0]))

    return solid - m3d.Manifold.batch_boolean(cuts, m3d.OpType.Add)


def build_pulse_clamp_ring():
    """
    4-bolt clamping bezel (PETG, qty 2) that seals the TPU or cast-silicone aneurysm flange
    against 07_pulse_housing_petg while leaving a Ø19.4 mm open viewing window for the swelling bulb.
    """
    ring = C.cyl(4.5, FLANGE_R, n=48)
    # Chamfered inner window so the flexible dome rolls cleanly with zero sharp-edge chafing
    win = C.cyl(6.5, DOME_R + 0.3, n=40).translate([0, 0, -1.0])
    chamf = m3d.Manifold.cylinder(2.2, DOME_R + 0.3, DOME_R + 1.8, 40).translate([0, 0, 2.5])
    cuts = [win, chamf]
    for deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(deg)
        cuts.append(C.cyl(8.0, P.M3_CLEAR_D / 2.0, n=20).translate([BOLT_R * math.cos(a), BOLT_R * math.sin(a), -1.0]))
    return ring - m3d.Manifold.batch_boolean(cuts, m3d.OpType.Add)


def build_pulse_aneurysm_bellows_tpu():
    """
    Direct-printed thin-wall (0.9 mm wall) translucent TPU 85A/95A 'aneurysm' pulse bulb (qty 2).
    Features a 2-rib concertina skirt + organic rounded dome that visibly expands on each
    peristaltic roller surge, plus an integral 2.0 mm sealing flange with 4x M3 holes.
    Print in translucent/clear TPU, 0.12 mm layers, 2 perimeters, 0% infill, zero supports.
    """
    # Integral flat sealing flange (Ø31.5 mm x 2.0 mm)
    flange = C.cyl(2.0, FLANGE_R - 0.3, n=48)

    # Outer 2-rib organic aneurysm profile (revolved via stacked frustums + dome cap)
    outer_segs = [
        m3d.Manifold.cylinder(2.5, 9.2, 8.2, 40).translate([0, 0, 1.8]),
        m3d.Manifold.cylinder(2.5, 8.2, 9.4, 40).translate([0, 0, 4.2]),
        m3d.Manifold.cylinder(2.5, 9.4, 8.0, 40).translate([0, 0, 6.6]),
        m3d.Manifold.sphere(8.0, 36).scale([1.0, 1.0, 0.65]).translate([0, 0, 8.8]),
    ]
    outer = flange + m3d.Manifold.batch_boolean(outer_segs, m3d.OpType.Add)

    # Inner hollow cavity (0.95 mm wall thickness everywhere for supple peristaltic expansion)
    t = 0.95
    inner_segs = [
        m3d.Manifold.cylinder(3.0, 9.2 - t, 9.2 - t, 40).translate([0, 0, -0.5]),
        m3d.Manifold.cylinder(2.5, 9.2 - t, 8.2 - t, 40).translate([0, 0, 1.8]),
        m3d.Manifold.cylinder(2.5, 8.2 - t, 9.4 - t, 40).translate([0, 0, 4.2]),
        m3d.Manifold.cylinder(2.5, 9.4 - t, 8.0 - t, 40).translate([0, 0, 6.6]),
        m3d.Manifold.sphere(8.0 - t, 36).scale([1.0, 1.0, 0.65]).translate([0, 0, 8.8]),
    ]
    inner = m3d.Manifold.batch_boolean(inner_segs, m3d.OpType.Add)

    cuts = [inner]
    for deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(deg)
        cuts.append(C.cyl(6.0, P.M3_CLEAR_D / 2.0, n=18).translate([BOLT_R * math.cos(a), BOLT_R * math.sin(a), -1.0]))
    return outer - m3d.Manifold.batch_boolean(cuts, m3d.OpType.Add)


def build_pulse_silicone_mold_cavity():
    """
    Outer female PETG silicone casting mold cup (42 x 42 x 19 mm, single body)
    for casting ultra-soft Ecoflex 00-30 / Dragon Skin 10 translucent silicone aneurysm bulbs
    (1.2 mm wall, Ø31.5 mm sealing flange) that fit directly into 07_pulse_housing_petg.
    """
    cup = C.chamfered_box(42.0, 42.0, 19.0, ch=1.5)
    flange_cav = C.cyl(4.0, FLANGE_R - 0.1, n=48).translate([0, 0, 16.6])
    dome_cav = (
        C.cyl(7.0, 9.2, n=40).translate([0, 0, 10.0])
        + m3d.Manifold.sphere(9.2, 36).scale([1.0, 1.0, 0.65]).translate([0, 0, 10.2])
    )
    align_holes = []
    for sx in (-16.0, 16.0):
        for sy in (-16.0, 16.0):
            align_holes.append(C.cyl(5.0, 2.1, n=20).translate([sx, sy, 14.5]))
    return cup - flange_cav - dome_cav - m3d.Manifold.batch_boolean(align_holes, m3d.OpType.Add)


def build_pulse_silicone_mold_core():
    """
    Inner male PETG silicone casting mold core plug (42 x 42 x 18.7 mm, single body).
    Mates with 07_pulse_silicone_mold_cavity_petg via 4 corner alignment pins to cast a
    uniform 1.2 mm wall silicone aneurysm dome with 2 perimeter air-vent ports.
    """
    lid = C.chamfered_box(42.0, 42.0, 5.0, ch=1.2)
    core_stem = C.cyl(9.2, 8.0, n=40).translate([0, 0, 4.5])
    core_tip = m3d.Manifold.sphere(8.0, 36).scale([1.0, 1.0, 0.65]).translate([0, 0, 13.5])
    align_pins = []
    for sx in (-16.0, 16.0):
        for sy in (-16.0, 16.0):
            align_pins.append(C.cyl(4.0, 1.9, n=20).translate([sx, sy, 4.8]))
    vents = [
        C.cyl(8.0, 1.5, n=16).translate([13.0, 0, -1.0]),
        C.cyl(8.0, 1.5, n=16).translate([-13.0, 0, -1.0]),
    ]
    return (
        lid + core_stem + core_tip + m3d.Manifold.batch_boolean(align_pins, m3d.OpType.Add)
        - m3d.Manifold.batch_boolean(vents, m3d.OpType.Add)
    )


def get_parts():
    return [
        ("07_pulse_housing_petg", build_pulse_housing(), "PETG"),
        ("07_pulse_clamp_ring_petg", build_pulse_clamp_ring(), "PETG"),
        ("07_pulse_aneurysm_bellows_tpu", build_pulse_aneurysm_bellows_tpu(), "TPU 95A"),
        ("07_pulse_silicone_mold_cavity_petg", build_pulse_silicone_mold_cavity(), "PETG"),
        ("07_pulse_silicone_mold_core_petg", build_pulse_silicone_mold_core(), "PETG"),
    ]
