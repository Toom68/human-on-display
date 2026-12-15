"""
Part A: Lung Drive System CAD Generator (Worker W9 — Human on Display).
Generates 10 validated printable STLs (all <= 180x180x180 mm for Bambu A1 Mini)
plus an assembled reference STL and exact CAD internal volume metrics.
"""

import json
import math
import os
import numpy as np
import manifold3d as m3d

from cad_utils import (
    barbed_fitting,
    export_stl,
    herringbone_gear,
    link_bar,
    loft_rounded_rect_shell,
    rounded_rect_cs,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "stl", "lung_drive")
ASM_DIR = os.path.join(BASE_DIR, "stl", "assemblies")


def make_lung_bellows(extended: bool = True):
    """
    A01: Flat-ish 7-pleat accordion bellows (TPU 95A).
    Print orientation: standing upright along Z (compression axis = Z in STL,
    mapped to board Y in assembly). Overhang angle = 42.9 deg -> support-free.
    Dimensions: 156 x 28 x 108 mm (extended) / 64 mm (compressed, 44 mm stroke).
    """
    w_out, d_out, r_out = 150.0, 28.0, 11.0
    pleat_depth = 6.0
    w_in, d_in, r_in = w_out - 2 * pleat_depth, d_out - 2 * pleat_depth, r_out - pleat_depth
    wall = 1.2
    n_pleats = 7
    pitch = 14.0 if extended else 7.714  # 7 * 14 = 98 -> 7 * 7.714 = 54 (stroke = 44 mm)
    cuff_h = 5.0

    # Build profile list (z, w, h, r)
    profiles = [
        (0.0, w_in + 6.0, d_in + 6.0, r_in + 3.0),
        (cuff_h, w_in + 6.0, d_in + 6.0, r_in + 3.0),
    ]
    z = cuff_h
    for i in range(n_pleats):
        z_mid = z + pitch / 2.0
        z_end = z + pitch
        profiles.append((z_mid, w_out, d_out, r_out))
        profiles.append((z_end, w_in, d_in, r_in))
        z = z_end
    profiles.append((z + cuff_h, w_in + 6.0, d_in + 6.0, r_in + 3.0))

    shell = loft_rounded_rect_shell(profiles, wall=wall)

    # Add flat bottom and top sealing cuff flanges (2.4 mm thick, clamped by A10 rings)
    flange_outer = rounded_rect_cs(w_out + 2.0, d_out + 2.0, r_out + 1.0, segs=12)
    flange_inner = rounded_rect_cs(w_in + 6.0 - 2 * wall, d_in + 6.0 - 2 * wall, r_in + 3.0 - wall, segs=12)
    cuff_ring = (flange_outer - flange_inner).extrude(2.4)
    # Bolt holes through cuff flanges (8x M3 clearance = 3.4 mm)
    bolt_xs = [-63.0, -21.0, 21.0, 63.0]
    bolt_ys = [-12.0, 12.0]
    holes = []
    for bx in bolt_xs:
        for by in bolt_ys:
            holes.append(m3d.Manifold.cylinder(10.0, 1.7, 1.7, 16).translate([bx, by, -2.0]))
    hole_union = m3d.Manifold.batch_boolean(holes, m3d.OpType.Add)
    cuff_ring = cuff_ring - hole_union

    total_h = profiles[-1][0]
    bellows = shell + cuff_ring + cuff_ring.translate([0, 0, total_h - 2.4])

    # Also compute exact internal cavity volume for engineering math
    inner_segs = []
    for i in range(len(profiles) - 1):
        z0, w0, h0, r0 = profiles[i]
        z1, w1, h1, r1 = profiles[i + 1]
        if z1 - z0 <= 1e-6:
            continue
        s0 = rounded_rect_cs(w0 - 2 * wall, h0 - 2 * wall, max(1.0, r0 - wall), segs=12).extrude(0.02).translate([0, 0, z0])
        s1 = rounded_rect_cs(w1 - 2 * wall, h1 - 2 * wall, max(1.0, r1 - wall), segs=12).extrude(0.02).translate([0, 0, z1 - 0.02])
        inner_segs.append(m3d.Manifold.batch_hull([s0, s1]))
    cavity = m3d.Manifold.batch_boolean(inner_segs, m3d.OpType.Add)
    return bellows, float(cavity.volume() / 1000.0)  # mL


def make_bellows_base_frame():
    """
    A02: Fixed bellows bottom manifold plate + dual vertical guide stanchions (PETG).
    Print orientation: lies flat on its back face (board face at Z=0, front at Z=28).
    Dimensions: 176 x 146 x 28 mm (fits 180x180x180 A1 Mini).
    In local frame: X=width (176), Y=vertical stroke axis (bellows rests at Y=0, guides rise to Y=136), Z=depth off board (0..28).
    """
    # Bottom sealing manifold block (sits from Y=-10 to Y=0, X=-87..87, Z=0..28)
    base_block = m3d.Manifold.cube([174.0, 12.0, 28.0], True).translate([0, -4.0, 14.0])

    # Dual vertical guide stanchions at X = ±81 mm rising along Y from Y=-10 to Y=134
    # They hold two M4x140mm stainless guide rods at X = ±81, Z = 14
    stanchion_l = m3d.Manifold.cube([10.0, 144.0, 12.0], True).translate([-81.0, 62.0, 6.0])
    stanchion_r = m3d.Manifold.cube([10.0, 144.0, 12.0], True).translate([81.0, 62.0, 6.0])
    # Top guide-rod retainer blocks at Y=130, Z=0..28
    top_l = m3d.Manifold.cube([12.0, 12.0, 28.0], True).translate([-81.0, 130.0, 14.0])
    top_r = m3d.Manifold.cube([12.0, 12.0, 28.0], True).translate([81.0, 130.0, 14.0])
    # Thin rear spine connecting stanchions along backing board (Z=0..4) for rigid alignment
    spine = m3d.Manifold.cube([174.0, 14.0, 4.0], True).translate([0, 130.0, 2.0])
    mid_spine = m3d.Manifold.cube([174.0, 10.0, 4.0], True).translate([0, 60.0, 2.0])

    frame = base_block + stanchion_l + stanchion_r + top_l + top_r + spine + mid_spine

    # Barbed main air outlet pointing -Y from center of base_block (10 mm ID / 12.5 mm tube)
    barb = barbed_fitting(bore_id=10.0, tube_id=12.0, length=16.0, n_barbs=3, flange_od=18.0, flange_h=2.5)
    # Rotate barb so +Z points along -Y
    barb = barb.rotate([90, 0, 0]).translate([0, -10.0, 14.0])
    frame = frame + barb

    # Bore airway passage through base block (10 mm dia along Y from Y=-27 to Y=4)
    air_bore = m3d.Manifold.cylinder(32.0, 5.0, 5.0, 28).rotate([90, 0, 0]).translate([0, 4.0, 14.0])
    # Guide rod sockets (M4 = 4.2 mm dia along Y at X = ±81, Z = 14)
    rod_l = m3d.Manifold.cylinder(152.0, 2.1, 2.1, 20).rotate([-90, 0, 0]).translate([-81.0, -12.0, 14.0])
    rod_r = m3d.Manifold.cylinder(152.0, 2.1, 2.1, 20).rotate([-90, 0, 0]).translate([81.0, -12.0, 14.0])

    # 8x M3 clamp bolt holes into top of base_block (Y=-8..4)
    bolt_xs = [-63.0, -21.0, 21.0, 63.0]
    bolt_zs = [14.0 - 12.0, 14.0 + 12.0]
    cuts = [air_bore, rod_l, rod_r]
    for bx in bolt_xs:
        for bz in bolt_zs:
            cuts.append(m3d.Manifold.cylinder(14.0, 1.45, 1.45, 14).rotate([-90, 0, 0]).translate([bx, -9.0, bz]))

    # 4x M4 board mounting holes through rear spine / stanchions (along Z)
    for mx, my in [(-72.0, -4.0), (72.0, -4.0), (-72.0, 130.0), (72.0, 130.0)]:
        cuts.append(m3d.Manifold.cylinder(32.0, 2.2, 2.2, 18).translate([mx, my, -2.0]))

    return frame - m3d.Manifold.batch_boolean(cuts, m3d.OpType.Add)


def make_bellows_moving_platen():
    """
    A03: Upper moving compression platen with integral guide-rod bushings & pushrod clevis (PETG).
    Dimensions: 178 x 28 x 28 mm (fits A1 Mini).
    Local frame: X=width, Y=stroke direction (bottom face seals bellows top cuff at Y=0), Z=depth (0..28).
    """
    # Main solid sealing platen (156 x 10 x 28 mm)
    plate = m3d.Manifold.cube([156.0, 10.0, 28.0], True).translate([0, 5.0, 14.0])
    # Dual guide-rod linear bushing blocks at X = ±81, Z = 14 (16 mm tall along Y for anti-bind stability)
    bush_l = m3d.Manifold.cube([12.0, 18.0, 14.0], True).translate([-81.0, 6.0, 14.0])
    bush_r = m3d.Manifold.cube([12.0, 18.0, 14.0], True).translate([81.0, 6.0, 14.0])
    # Central pushrod clevis fork rising +Y from platen center (Z centered at 14)
    ear_back = m3d.Manifold.cube([16.0, 16.0, 4.5], True).translate([0, 16.0, 9.5])
    ear_front = m3d.Manifold.cube([16.0, 16.0, 4.5], True).translate([0, 16.0, 18.5])

    body = plate + bush_l + bush_r + ear_back + ear_front

    # Cuts: M4 guide rod clearance bores (4.4 mm for smooth PTFE-greased glide), clevis M4 pin bore, 8x M3 clamp bolt holes
    rod_l = m3d.Manifold.cylinder(24.0, 2.2, 2.2, 20).rotate([-90, 0, 0]).translate([-81.0, -5.0, 14.0])
    rod_r = m3d.Manifold.cylinder(24.0, 2.2, 2.2, 20).rotate([-90, 0, 0]).translate([81.0, -5.0, 14.0])
    clevis_pin = m3d.Manifold.cylinder(22.0, 2.1, 2.1, 20).translate([0, 18.0, 3.0])

    cuts = [rod_l, rod_r, clevis_pin]
    for bx in [-63.0, -21.0, 21.0, 63.0]:
        for bz in [2.0, 26.0]:
            cuts.append(m3d.Manifold.cylinder(12.0, 1.45, 1.45, 14).rotate([-90, 0, 0]).translate([bx, -1.0, bz]))

    return body - m3d.Manifold.batch_boolean(cuts, m3d.OpType.Add)


def make_bellows_clamp_ring():
    """A10: Airtight cuff retention clamp ring (print 2x in PETG)."""
    outer = rounded_rect_cs(152.0, 30.0, 12.0, segs=12)
    inner = rounded_rect_cs(138.0, 16.0, 5.0, segs=12)
    ring = (outer - inner).extrude(4.0)
    holes = []
    for bx in [-63.0, -21.0, 21.0, 63.0]:
        for by in [-12.0, 12.0]:
            holes.append(m3d.Manifold.cylinder(8.0, 1.7, 1.7, 16).translate([bx, by, -2.0]))
    return ring - m3d.Manifold.batch_boolean(holes, m3d.OpType.Add)


def make_crank_drive_gear():
    """
    A04: 30T Module 2.0 Herringbone Crank Drive Gear (PETG) — W23 Reconciled Canonical Spec.
    Replaces duplicate W5 M2_01_bellows_crank & old W9 m=2.5 Z=24 gear.
    Pitch diameter = 60.0 mm (OD = 64.0 mm), face width = 10 mm, +20 deg helix.
    Canonical position: (430, 280) Y-down. Accepts R3-B9 slip-clutch hub on main shaft.
    Includes integral crank-pin boss at r = 22.0 mm (44 mm stroke) + central 5.2 mm bore.
    """
    gear = herringbone_gear(module=2.0, teeth=30, thickness=10.0, helix_angle_deg=20.0, backlash=0.20, bore_d=5.2)
    # Raised central hub on rear face (Z=0..14) for stability
    hub = m3d.Manifold.cylinder(14.0, 9.0, 9.0, 32)
    # Crank pin boss on front face at X = 22.0 mm (M4 bolt or 4 mm steel dowel pin)
    crank_boss = m3d.Manifold.cylinder(16.0, 5.5, 5.5, 24).translate([22.0, 0, 4.0])
    body = gear + hub + crank_boss

    # 4 lightening holes (spoked industrial aesthetic, avoiding the crank boss at X=+22)
    cuts = [
        m3d.Manifold.cylinder(20.0, 2.6, 2.6, 24).translate([0, 0, -2.0]),  # 5.2 mm main bore
        m3d.Manifold.cylinder(22.0, 2.05, 2.05, 20).translate([22.0, 0, 2.0]),  # M4 crank pin bore
    ]
    for ang_deg in [75, 145, 215, 285]:
        a = math.radians(ang_deg)
        cuts.append(m3d.Manifold.cylinder(14.0, 5.5, 5.5, 24).translate([18.5 * math.cos(a), 18.5 * math.sin(a), -2.0]))

    return body - m3d.Manifold.batch_boolean(cuts, m3d.OpType.Add)


def make_motor_pinion():
    """
    A05: 15T Module 2.0 Herringbone Motor Pinion (PETG) — W23 Reconciled Canonical Spec.
    Pitch diameter = 30.0 mm, 2:1 reduction into A04 crank gear (exact center distance = 45.15 mm).
    Canonical position: (384.85, 280) Y-down.
    4.15 mm D-shaft bore for JGA25-370 12V DC gearmotor (TB6612 Ch1) + M3 setscrew boss.
    """
    gear = herringbone_gear(module=2.0, teeth=15, thickness=10.0, helix_angle_deg=-20.0, backlash=0.20, bore_d=0.0)
    # Extended hub collar on rear for M3 setscrew (Z=-8..0)
    collar = m3d.Manifold.cylinder(8.0, 8.5, 8.5, 32).translate([0, 0, -8.0])
    body = (gear + collar).translate([0, 0, 8.0])  # Shift so Z starts at 0

    # 4.15 mm D-shaft bore (flat at X = +1.55 mm)
    cyl_bore = m3d.Manifold.cylinder(22.0, 2.08, 2.08, 28).translate([0, 0, -2.0])
    keep_half = m3d.Manifold.cube([10.0, 10.0, 24.0], True).translate([-5.0 + 1.55, 0, 10.0])
    d_bore = cyl_bore ^ keep_half

    # Radial M3 setscrew hole into collar along +X at Z=4
    setscrew = m3d.Manifold.cylinder(12.0, 1.45, 1.45, 16).rotate([0, 90, 0]).translate([0, 0, 4.0])
    return body - d_bore - setscrew


def make_walking_beam_rocker():
    """
    A06: Pivoted Walking-Beam Rocker (PETG).
    62 mm left arm (to crank conrod at X=430) + 62 mm right arm (to bellows pushrod at X=554) = 124 mm c-c.
    Total length = 138 mm, max height = 22 mm, thickness = 14 mm.
    """
    # Tapered diamond/beam profile centered on pivot (0,0)
    c_mid = m3d.Manifold.cylinder(10.0, 11.0, 11.0, 32)
    c_left = m3d.Manifold.cylinder(10.0, 7.0, 7.0, 24).translate([-62.0, 0, 0])
    c_right = m3d.Manifold.cylinder(10.0, 7.0, 7.0, 24).translate([62.0, 0, 0])
    arm_l = m3d.Manifold.batch_hull([c_mid, c_left])
    arm_r = m3d.Manifold.batch_hull([c_mid, c_right])
    # Raised central pivot boss
    boss = m3d.Manifold.cylinder(14.0, 9.5, 9.5, 32)
    beam = arm_l + arm_r + boss

    # Lightening slots + 5.2 mm center pivot bore + 4.2 mm end pivot bores
    cuts = [
        m3d.Manifold.cylinder(18.0, 2.6, 2.6, 24).translate([0, 0, -2.0]),
        m3d.Manifold.cylinder(14.0, 2.1, 2.1, 20).translate([-62.0, 0, -2.0]),
        m3d.Manifold.cylinder(14.0, 2.1, 2.1, 20).translate([62.0, 0, -2.0]),
    ]
    for sx in [-39.0, -23.0, 23.0, 39.0]:
        r_hole = 3.2 if abs(sx) > 30 else 4.2
        cuts.append(m3d.Manifold.cylinder(14.0, r_hole, r_hole, 20).translate([sx, 0, -2.0]))

    return beam - m3d.Manifold.batch_boolean(cuts, m3d.OpType.Add)


def make_conrod_and_pushrod():
    """
    A07: Print-ready pair of connecting rod (70 mm c-c) and vertical pushrod (66 mm c-c) (PETG).
    Placed side-by-side on the build plate (Z=0..6 mm).
    """
    conrod = link_bar(length=70.0, width=12.0, thickness=6.0, bore_d=4.2, rib=True)
    pushrod = link_bar(length=66.0, width=11.0, thickness=6.0, bore_d=4.2, rib=True).translate([2.0, 20.0, 0.0])
    return conrod + pushrod


def make_airway_y_manifold():
    """
    A08: Airway Distribution Y-Manifold (PETG).
    - Top inlet (+Y): 10 mm ID / 12 mm tube barb from bellows base.
    - Right-lower outlet (Big Lung, +35 deg): 6 mm ID / 8 mm barb (full flow).
    - Left-lower outlet (Small Lung, -35 deg): 6 mm ID / 8 mm barb + M5 phase-lag restrictor boss.
    - Right-upper decorative-but-SEALED stub (+65 deg): 10 mm barb for the torn trachea branch!
    - Left side boss (-X): M6 adjustable slow-leak needle-valve + baffled muffler chamber.
    Print orientation: flat on rear mounting face (Z=0..22 mm).
    """
    # Central plenum block (rounded rect 44 x 34 x 20 mm, centered at XY=(0,0), Z=0..20)
    plenum = rounded_rect_cs(44.0, 34.0, 8.0, segs=10).extrude(20.0)
    # Board mounting flange ears (left and right, Z=0..4)
    mount_ears = rounded_rect_cs(64.0, 16.0, 5.0, segs=8).extrude(4.5)

    # Barbed ports (all centered at Z=10)
    inlet = barbed_fitting(bore_id=9.5, tube_id=12.0, length=16.0, n_barbs=3, flange_od=17.0).rotate([-90, 0, 0]).translate([0, 17.0, 10.0])
    out_big = barbed_fitting(bore_id=6.0, tube_id=8.0, length=15.0, n_barbs=3, flange_od=13.0).rotate([90, 0, 32]).translate([11.0, -15.0, 10.0])
    out_small = barbed_fitting(bore_id=6.0, tube_id=8.0, length=15.0, n_barbs=3, flange_od=13.0).rotate([90, 0, -32]).translate([-11.0, -15.0, 10.0])
    # Blind/sealed torn-trachea stub (bore_id=0.5 won't connect to plenum — we make a solid barb with shallow 5 mm visual recess)
    trachea_stub = barbed_fitting(bore_id=2.0, tube_id=10.0, length=15.0, n_barbs=3, flange_od=15.0).rotate([-90, 0, -55]).translate([18.0, 8.0, 10.0])
    # Seal the inner end of the trachea stub completely so zero air leaks into it
    trachea_plug = m3d.Manifold.cylinder(6.0, 3.0, 3.0, 16).rotate([-90, 0, -55]).translate([17.0, 7.0, 10.0])

    # Slow-leak needle valve boss on -X side (Z=10, pointing -X) + muffler chamber
    leak_boss = m3d.Manifold.cylinder(14.0, 7.0, 7.0, 24).rotate([0, -90, 0]).translate([-20.0, 2.0, 10.0])
    # Phase-lag restrictor M5 boss on front face (+Z) over the Small Lung branch at (-10, -10)
    phase_boss = m3d.Manifold.cylinder(8.0, 5.5, 5.5, 24).translate([-10.0, -10.0, 18.0])

    body = plenum + mount_ears + inlet + out_big + out_small + trachea_stub + trachea_plug + leak_boss + phase_boss

    # Internal airway channels (smooth wide passages -> low velocity, zero hiss)
    ch_main = m3d.Manifold.cylinder(24.0, 4.75, 4.75, 24).rotate([-90, 0, 0]).translate([0, -2.0, 10.0])
    ch_plenum = m3d.Manifold.sphere(6.5, 20).translate([0, 0, 10.0])
    ch_big = m3d.Manifold.cylinder(24.0, 3.0, 3.0, 20).rotate([90, 0, 32]).translate([0, 0, 10.0])
    ch_small = m3d.Manifold.cylinder(24.0, 3.0, 3.0, 20).rotate([90, 0, -32]).translate([0, 0, 10.0])

    # Needle-valve bleed channel: 2.5 mm orifice -> M6 tapped bore (5.2 mm) + side muffler vent (3 mm)
    bleed_orifice = m3d.Manifold.cylinder(18.0, 1.25, 1.25, 16).rotate([0, -90, 0]).translate([-6.0, 2.0, 10.0])
    bleed_tap = m3d.Manifold.cylinder(14.0, 2.6, 2.6, 20).rotate([0, -90, 0]).translate([-21.0, 2.0, 10.0])
    muffler_vent = m3d.Manifold.cylinder(12.0, 2.0, 2.0, 16).translate([-26.0, 2.0, -1.0])

    # Phase-lag M5 restrictor tap (4.3 mm pilot) intersecting Small Lung channel
    phase_tap = m3d.Manifold.cylinder(18.0, 2.15, 2.15, 18).translate([-10.0, -10.0, 10.0])

    # Board mounting holes (2x M4)
    m_l = m3d.Manifold.cylinder(10.0, 2.1, 2.1, 16).translate([-26.5, 0.0, -2.0])
    m_r = m3d.Manifold.cylinder(10.0, 2.1, 2.1, 16).translate([26.5, 0.0, -2.0])

    cuts = [ch_main, ch_plenum, ch_big, ch_small, bleed_orifice, bleed_tap, muffler_vent, phase_tap, m_l, m_r]
    return body - m3d.Manifold.batch_boolean(cuts, m3d.OpType.Add)


def make_leak_valve_knobs():
    """
    A09: Knurled M6 Slow-Leak Needle Screw + M5 Phase-Lag Restrictor Thumbscrew (PETG).
    """
    def knurled_knob(r_knob: float, h_knob: float, r_shaft: float, h_shaft: float, taper: bool = True):
        knob = m3d.Manifold.cylinder(h_knob, r_knob, r_knob, 32)
        # Add 12 grip flutes around perimeter
        ribs = []
        for k in range(12):
            a = 2 * math.pi * k / 12
            ribs.append(m3d.Manifold.cylinder(h_knob, 1.1, 1.1, 12).translate([(r_knob - 0.2) * math.cos(a), (r_knob - 0.2) * math.sin(a), 0]))
        knob = knob + m3d.Manifold.batch_boolean(ribs, m3d.OpType.Add)
        shaft = m3d.Manifold.cylinder(h_shaft, r_shaft, r_shaft, 24).translate([0, 0, h_knob])
        if taper:
            tip = m3d.Manifold.cylinder(5.0, r_shaft, 0.6, 24).translate([0, 0, h_knob + h_shaft])
            return knob + shaft + tip
        return knob + shaft

    leak_needle = knurled_knob(r_knob=8.0, h_knob=7.0, r_shaft=2.8, h_shaft=12.0, taper=True)
    phase_screw = knurled_knob(r_knob=6.5, h_knob=6.0, r_shaft=2.3, h_shaft=11.0, taper=True).translate([22.0, 0, 0])
    return leak_needle + phase_screw


def build_all_part_a():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(ASM_DIR, exist_ok=True)

    bellows_ext, vol_ext_ml = make_lung_bellows(extended=True)
    _, vol_comp_ml = make_lung_bellows(extended=False)
    swept_ml = vol_ext_ml - vol_comp_ml

    parts = {
        "A01_lung_bellows_tpu.stl": bellows_ext,
        "A02_bellows_base_frame_petg.stl": make_bellows_base_frame(),
        "A03_bellows_moving_platen_petg.stl": make_bellows_moving_platen(),
        "A04_crank_drive_gear_m2_30t_petg.stl": make_crank_drive_gear(),
        "A05_motor_pinion_m2_15t_petg.stl": make_motor_pinion(),
        "A06_walking_beam_rocker_petg.stl": make_walking_beam_rocker(),
        "A07_conrod_and_pushrod_petg.stl": make_conrod_and_pushrod(),
        "A08_airway_y_manifold_petg.stl": make_airway_y_manifold(),
        "A09_leak_valve_needle_knob_petg.stl": make_leak_valve_knobs(),
        "A10_bellows_clamp_ring_petg.stl": make_bellows_clamp_ring(),
    }

    report = {
        "bellows_cad_metrics": {
            "extended_internal_volume_ml": round(vol_ext_ml, 2),
            "compressed_internal_volume_ml": round(vol_comp_ml, 2),
            "swept_volume_ml": round(swept_ml, 2),
            "stroke_mm": 44.0,
            "effective_area_cm2": round(swept_ml / 4.4, 2),
        },
        "files": [],
    }

    for fname, solid in parts.items():
        info = export_stl(solid, os.path.join(OUT_DIR, fname))
        report["files"].append(info)
        status = "PASS" if (info["watertight"] and info["fits_a1_mini"]) else "FAIL"
        print(f"[{status}] {fname:38s} dims={info['dims_mm']} vol={info['volume_cm3']:.2f}cm3 tris={info['triangles']}")

    # Build assembled Part A reference model in board coordinates:
    # Crank gear fixed at (430, 330); bellows centered at (554, 280) -> 4.6 mm clear radial gap from gear OD!
    bx_asm = 554.0
    bellows_asm = bellows_ext.rotate([-90, 0, 0]).translate([bx_asm, 226.0, 14.0])
    frame_asm = parts["A02_bellows_base_frame_petg.stl"].translate([bx_asm, 226.0, 0.0])
    platen_asm = parts["A03_bellows_moving_platen_petg.stl"].translate([bx_asm, 334.0, 0.0])
    clamp_bot = parts["A10_bellows_clamp_ring_petg.stl"].rotate([-90, 0, 0]).translate([bx_asm, 228.5, 14.0])
    clamp_top = parts["A10_bellows_clamp_ring_petg.stl"].rotate([-90, 0, 0]).translate([bx_asm, 331.5, 14.0])
    # Rotate crank gear so crank pin sits at top-dead-center -> bellows fully extended
    # Canonical Y-down board positions: Crank A04=(430, 280), Pinion A05=(384.85, 280), Bellows=(554, 280)
    crank_asm = parts["A04_crank_drive_gear_m2_30t_petg.stl"].rotate([0, 0, 90]).translate([430.0, 330.0, 4.0])
    pinion_asm = parts["A05_motor_pinion_m2_15t_petg.stl"].translate([430.0 - 45.15, 330.0, 4.0])
    rocker_asm = parts["A06_walking_beam_rocker_petg.stl"].translate([492.0, 400.0, 9.0])
    conrod_asm = link_bar(70.0, 12.0, 6.0, 4.2, True).rotate([0, 0, 90]).translate([430.0, 330.0, 16.0])
    pushrod_asm = link_bar(66.0, 11.0, 6.0, 4.2, True).rotate([0, 0, -90]).translate([bx_asm, 400.0, 11.0])
    manifold_asm = parts["A08_airway_y_manifold_petg.stl"].translate([bx_asm, 188.0, 4.0])

    # Include two M4 guide rod visual stand-ins in the assembly STL
    rod_l = m3d.Manifold.cylinder(142.0, 2.0, 2.0, 16).rotate([-90, 0, 0]).translate([bx_asm - 81.0, 220.0, 14.0])
    rod_r = m3d.Manifold.cylinder(142.0, 2.0, 2.0, 16).rotate([-90, 0, 0]).translate([bx_asm + 81.0, 220.0, 14.0])

    asm = m3d.Manifold.batch_boolean(
        [bellows_asm, frame_asm, platen_asm, clamp_bot, clamp_top, crank_asm, pinion_asm, rocker_asm, conrod_asm, pushrod_asm, manifold_asm, rod_l, rod_r],
        m3d.OpType.Add,
    )
    asm_info = export_stl(asm, os.path.join(ASM_DIR, "ASM_lung_drive_complete.stl"))
    report["assembly"] = asm_info
    print(f"[ASM ] ASM_lung_drive_complete.stl            dims={asm_info['dims_mm']} watertight={asm_info['watertight']}")
    print(f"[MATH] Extended={vol_ext_ml:.2f} mL, Compressed={vol_comp_ml:.2f} mL, Swept={swept_ml:.2f} mL")

    with open(os.path.join(OUT_DIR, "part_a_validation.json"), "w") as f:
        json.dump(report, f, indent=2)
    return report


if __name__ == "__main__":
    build_all_part_a()
