#!/usr/bin/env python3
"""
Parametric Small Mechanisms CAD Generator
Project: HUMAN ON DISPLAY (Worker W5 — Gear System)

Generates watertight/manifold 3D meshes (STL) for all auxiliary mechanisms:
  1. Heart-pulse Ratchet / Escapement (escape wheel + anchor pallet fork)
  2. Cam-Tapper (snail/lobe cam + pivoted rocker hammer arm)
  3. Worm + Helical Worm Wheel Set + Pillow-Block Mounting Bracket (20:1 slow drive)
  4. Printable Link Chain + Sprockets (pitch 8mm) + Disengaged Throat Voice Pulley

Dependencies: numpy, manifold3d, trimesh, gears_gen
"""

import math
import numpy as np
import manifold3d as m3d
import trimesh

from gears_gen import (
    make_gear,
    manifold_to_trimesh,
    validate_mesh,
    FDM_BORE_CLEARANCE_SLIDE,
    FDM_BORE_CLEARANCE_PRESS,
)


# ---------------------------------------------------------------------------
# 1. Heart-Pulse Ratchet / Escapement (Anchor + Escape Wheel)
# ---------------------------------------------------------------------------
def make_escape_wheel(
    teeth: int = 15,
    outer_radius: float = 22.0,
    root_radius: float = 16.5,
    thickness: float = 6.0,
    bore_diameter: float = 4.2,
    n_spokes: int = 5,
) -> m3d.Manifold:
    """
    Asymmetric sawtooth/hooked clockwork escape wheel for (280, 310).
    Hooked tips engage the anchor pallets crisply on each simulated heartbeat tick.
    """
    pts = []
    step = 2.0 * math.pi / teeth
    for k in range(teeth):
        a0 = k * step
        # Forward-raked asymmetric tooth: steep locking face, sloped trailing back
        p_root1 = (root_radius * math.cos(a0), root_radius * math.sin(a0))
        p_tip1 = (outer_radius * math.cos(a0 + 0.10 * step), outer_radius * math.sin(a0 + 0.10 * step))
        p_tip2 = (outer_radius * math.cos(a0 + 0.22 * step), outer_radius * math.sin(a0 + 0.22 * step))
        p_mid = ((root_radius + 0.35 * (outer_radius - root_radius)) * math.cos(a0 + 0.50 * step),
                 (root_radius + 0.35 * (outer_radius - root_radius)) * math.sin(a0 + 0.50 * step))
        pts.extend([p_root1, p_tip1, p_tip2, p_mid])

    wheel = m3d.Manifold.extrude(m3d.CrossSection([pts]), thickness)

    # Lightening holes
    hub_r = 0.5 * bore_diameter + 3.2
    rim_in = root_radius - 2.8
    if rim_in - hub_r >= 4.5:
        mid_r = 0.5 * (rim_in + hub_r)
        hr = min(0.36 * (rim_in - hub_r), 0.34 * (2.0 * math.pi * mid_r / n_spokes))
        for i in range(n_spokes):
            ang = 2.0 * math.pi * i / n_spokes
            h = m3d.Manifold.cylinder(thickness + 2.0, hr, hr, 24).translate(
                [mid_r * math.cos(ang), mid_r * math.sin(ang), -1.0]
            )
            wheel = wheel - h

    # Raised hub + center bore
    hub = m3d.Manifold.cylinder(thickness + 2.0, hub_r, hub_r, 36)
    bore = m3d.Manifold.cylinder(thickness + 4.0, 0.5 * bore_diameter, 0.5 * bore_diameter, 36).translate([0, 0, -1.0])
    return (wheel + hub) - bore


def make_escapement_anchor(
    wheel_outer_r: float = 22.0,
    pivot_distance: float = 31.0,
    thickness: float = 6.0,
    pivot_bore: float = 3.2,
    arm_length: float = 26.0,
) -> m3d.Manifold:
    """
    Anchor pallet fork pivoted at origin (0, 0), embracing an escape wheel
    centered at (0, -pivot_distance). Includes upper linkage arm with 2.2mm
    clevis hole driven by the heart-pulse servo/linkage.
    """
    # Build two curved anchor arms spanning +/- 38 degrees around the wheel
    arm_r = pivot_distance - wheel_outer_r + 6.5  # approx clearance arc
    span_deg = 42.0
    n_arc = 14
    # Outer arch + inner arch centered around (0, -pivot_distance)
    r_arch_in = wheel_outer_r + 1.8
    r_arch_out = wheel_outer_r + 7.0
    ang_start = math.radians(90.0 - span_deg)
    ang_end = math.radians(90.0 + span_deg)

    outer_pts = [(r_arch_out * math.cos(a), -pivot_distance + r_arch_out * math.sin(a))
                 for a in np.linspace(ang_start, ang_end, n_arc)]
    # Left (exit) pallet tooth dipping inward toward wheel teeth
    a_left = ang_end
    pallet_in_r = wheel_outer_r - 3.6
    left_pallet = [
        (pallet_in_r * math.cos(a_left - 0.03), -pivot_distance + pallet_in_r * math.sin(a_left - 0.03)),
        (pallet_in_r * math.cos(a_left - 0.11), -pivot_distance + pallet_in_r * math.sin(a_left - 0.11)),
    ]
    inner_pts = [(r_arch_in * math.cos(a), -pivot_distance + r_arch_in * math.sin(a))
                 for a in np.linspace(ang_end - 0.14, ang_start + 0.14, n_arc - 2)]
    # Right (entry) pallet tooth dipping inward
    a_right = ang_start
    right_pallet = [
        (pallet_in_r * math.cos(a_right + 0.11), -pivot_distance + pallet_in_r * math.sin(a_right + 0.11)),
        (pallet_in_r * math.cos(a_right + 0.03), -pivot_distance + pallet_in_r * math.sin(a_right + 0.03)),
    ]

    arch_poly = outer_pts + left_pallet + inner_pts + right_pallet
    arch = m3d.Manifold.extrude(m3d.CrossSection([arch_poly]), thickness)

    # Stem connecting arch top to pivot boss at (0,0) and actuator arm extending to (0, +arm_length)
    y_arch_top = -pivot_distance + r_arch_in + 2.0
    stem_h = arm_length - y_arch_top
    stem = m3d.Manifold.cube([6.5, stem_h, thickness], center=False).translate([-3.25, y_arch_top, 0.0])

    pivot_boss = m3d.Manifold.cylinder(thickness + 2.0, 5.5, 5.5, 32)
    clevis_boss = m3d.Manifold.cylinder(thickness, 4.2, 4.2, 24).translate([0.0, arm_length, 0.0])

    body = arch + stem + pivot_boss + clevis_boss

    # Subtract pivot bore and linkage clevis hole (2.2 mm for wire/M2 link)
    p_hole = m3d.Manifold.cylinder(thickness + 4.0, 0.5 * pivot_bore, 0.5 * pivot_bore, 32).translate([0, 0, -1.0])
    c_hole = m3d.Manifold.cylinder(thickness + 2.0, 1.15, 1.15, 20).translate([0.0, arm_length, -1.0])
    return body - p_hole - c_hole


# ---------------------------------------------------------------------------
# 2. Cam-Tapper (Asymmetric Snail Drop Cam + Rocker Hammer Arm)
# ---------------------------------------------------------------------------
def make_cam_lobe(
    base_radius: float = 10.5,
    lift_mm: float = 6.5,
    lobes: int = 2,
    thickness: float = 6.0,
    bore_diameter: float = 4.2,
) -> m3d.Manifold:
    """
    Multi-lobe snail drop cam mounted coaxially with a driven gear at (655, 110).
    Slowly lifts the rocker follower, then drops it sharply onto the flesh patch.
    """
    n_pts = 96
    pts = []
    for i in range(n_pts):
        ang = 2.0 * math.pi * i / n_pts
        # Phase within lobe [0, 1)
        phase = (lobes * i / n_pts) % 1.0
        if phase < 0.80:
            # Smooth rise from base_radius to base_radius + lift_mm
            u = phase / 0.80
            r = base_radius + lift_mm * (0.5 - 0.5 * math.cos(math.pi * u))
        else:
            # Rapid smooth drop back to base_radius
            u = (phase - 0.80) / 0.20
            r = base_radius + lift_mm * (0.5 + 0.5 * math.cos(math.pi * u))
        pts.append((r * math.cos(ang), r * math.sin(ang)))

    cam = m3d.Manifold.extrude(m3d.CrossSection([pts]), thickness)
    hub = m3d.Manifold.cylinder(thickness + 3.0, 0.5 * bore_diameter + 3.2, 0.5 * bore_diameter + 3.2, 32)
    bore = m3d.Manifold.cylinder(thickness + 5.0, 0.5 * bore_diameter, 0.5 * bore_diameter, 32).translate([0, 0, -1.0])
    return (cam + hub) - bore


def make_cam_follower_arm(
    arm_length: float = 44.0,
    cam_contact_x: float = 16.0,
    thickness: float = 5.5,
    pivot_bore: float = 3.2,
) -> m3d.Manifold:
    """
    Pivoted rocker arm for cam-tapper:
      - Pivot at (0, 0)
      - Rounded follower shoe at (cam_contact_x, -4.5) riding on cam lobe
      - Weighted rounded hammer pad at (arm_length, 0) that taps the flesh patch
    """
    # Main tapered lever bar
    bar_pts = [
        (-5.0, -4.0),
        (arm_length, -2.5),
        (arm_length, 2.5),
        (-5.0, 4.0),
    ]
    bar = m3d.Manifold.extrude(m3d.CrossSection([bar_pts]), thickness)
    pivot_boss = m3d.Manifold.cylinder(thickness + 2.0, 5.2, 5.2, 28)
    shoe = m3d.Manifold.cylinder(thickness, 4.0, 4.0, 24).translate([cam_contact_x, -4.5, 0.0])
    hammer = m3d.Manifold.cylinder(thickness + 2.5, 6.0, 5.0, 28).translate([arm_length, 0.0, 0.0])

    body = bar + pivot_boss + shoe + hammer
    p_hole = m3d.Manifold.cylinder(thickness + 4.0, 0.5 * pivot_bore, 0.5 * pivot_bore, 28).translate([0, 0, -1.0])
    return body - p_hole


# ---------------------------------------------------------------------------
# 3. Worm + Helical Worm Wheel Set + Pillow-Block Bracket (20:1 slow drive)
# ---------------------------------------------------------------------------
def worm_lead_angle_deg(module: float, worm_pitch_r: float) -> float:
    """Lead angle lambda = atan(m / (2 * r_p_worm)) in degrees for single-start worm."""
    return math.degrees(math.atan(module / (2.0 * worm_pitch_r)))


def make_worm_screw(
    module: float = 2.0,
    pitch_radius: float = 7.0,
    length: float = 34.0,
    bore_diameter: float = 4.15,
) -> m3d.Manifold:
    """
    Exact single-start cylindrical worm screw with axial pitch p = pi * module.
    Constructed via helical extrusion of a trapezoidal single-lobe cross-section
    twisted by 360 * (length / p) degrees — 100% watertight and manifold.
    Print vertically on bed (Z = 0 .. length) with brim.
    """
    axial_pitch = math.pi * module
    r_root = pitch_radius - 1.15 * module
    r_tip = pitch_radius + 0.90 * module

    # 2D cross-section: 1-start trapezoidal ridge spanning ~130 deg of circle
    n_pts = 72
    pts = []
    for i in range(n_pts):
        ang = 2.0 * math.pi * i / n_pts
        u = i / n_pts  # [0, 1)
        # Trapezoidal tooth profile in phase u:
        # 0.00..0.10: ramp up, 0.10..0.34: crest, 0.34..0.44: ramp down, 0.44..1.00: root
        if u < 0.10:
            r = r_root + (r_tip - r_root) * (u / 0.10)
        elif u < 0.34:
            r = r_tip
        elif u < 0.44:
            r = r_tip - (r_tip - r_root) * ((u - 0.34) / 0.10)
        else:
            r = r_root
        pts.append((r * math.cos(ang), r * math.sin(ang)))

    cs = m3d.CrossSection([pts])
    n_turns = length / axial_pitch
    twist_deg = 360.0 * n_turns
    n_div = max(48, int(n_turns * 24))
    thread_body = m3d.Manifold.extrude(cs, length, n_divisions=n_div, twist_degrees=twist_deg)

    # End journals (4mm smooth cylindrical bearing shoulders on both ends)
    journal_len = 4.0
    j_bot = m3d.Manifold.cylinder(journal_len, r_root + 0.2, r_root + 0.2, 32)
    j_top = m3d.Manifold.cylinder(journal_len, r_root + 0.2, r_root + 0.2, 32).translate([0, 0, length - journal_len])
    total = thread_body + j_bot + j_top

    bore = m3d.Manifold.cylinder(length + 4.0, 0.5 * bore_diameter, 0.5 * bore_diameter, 32).translate([0, 0, -1.0])
    return total - bore


def make_worm_wheel(
    module: float = 2.0,
    teeth: int = 20,
    worm_pitch_r: float = 7.0,
    thickness: float = 8.0,
    bore_diameter: float = 4.2,
) -> m3d.Manifold:
    """
    20-tooth helical worm wheel mating at 90 degrees with make_worm_screw().
    Helix angle equals the worm's lead angle (~8.13 deg for m=2.0, r_p=7.0).
    Center distance = worm_pitch_r + (m * teeth / 2) + 0.15 mm.
    """
    lead_deg = worm_lead_angle_deg(module, worm_pitch_r)
    return make_gear(
        module=module,
        teeth=teeth,
        thickness=thickness,
        gear_type="helical",
        helix_angle=lead_deg,
        bore_diameter=bore_diameter,
        spoke_style="holes",
        n_spokes=5,
    )


def make_worm_bracket(
    worm_length: float = 34.0,
    shaft_height_z: float = 12.0,
    shaft_dia: float = 4.25,
) -> m3d.Manifold:
    """
    U-shaped printable pillow-block cradle holding the worm screw parallel to
    the board face at height shaft_height_z, with two M3 mounting ears.
    """
    wall = 5.0
    clear = 0.6
    inner_span = worm_length + 2.0 * clear
    total_x = inner_span + 2.0 * wall
    width_y = 14.0
    base_t = 4.0

    # Base plate with M3 mounting tabs extending in Y
    base = m3d.Manifold.cube([total_x, width_y, base_t], center=False).translate([-0.5 * total_x, -0.5 * width_y, 0.0])
    ear1 = m3d.Manifold.cube([12.0, width_y + 12.0, base_t], center=False).translate([-0.5 * total_x, -0.5 * (width_y + 12.0), 0.0])
    ear2 = m3d.Manifold.cube([12.0, width_y + 12.0, base_t], center=False).translate([0.5 * total_x - 12.0, -0.5 * (width_y + 12.0), 0.0])

    # Two upright bearing towers
    tower_h = shaft_height_z + 6.5
    t1 = m3d.Manifold.cube([wall, width_y, tower_h], center=False).translate([-0.5 * total_x, -0.5 * width_y, 0.0])
    t2 = m3d.Manifold.cube([wall, width_y, tower_h], center=False).translate([0.5 * total_x - wall, -0.5 * width_y, 0.0])

    body = base + ear1 + ear2 + t1 + t2

    # Horizontal worm shaft bore through both towers along X
    shaft_hole = (
        m3d.Manifold.cylinder(total_x + 4.0, 0.5 * shaft_dia, 0.5 * shaft_dia, 28)
        .rotate([0, 90, 0])
        .translate([-0.5 * total_x - 2.0, 0.0, shaft_height_z])
    )
    body = body - shaft_hole

    # Four M3 mounting screw holes in tabs
    for sx in (-0.5 * total_x + 6.0, 0.5 * total_x - 6.0):
        for sy in (-(0.5 * width_y + 3.5), +(0.5 * width_y + 3.5)):
            mh = m3d.Manifold.cylinder(base_t + 2.0, 1.65, 1.65, 20).translate([sx, sy, -1.0])
            body = body - mh

    return body


# ---------------------------------------------------------------------------
# 4. Printable Roller Chain + Sprockets + Throat Disengaged Voice Pulley
# ---------------------------------------------------------------------------
def make_sprocket(
    teeth: int = 12,
    pitch: float = 8.0,
    roller_dia: float = 4.2,
    thickness: float = 4.5,
    bore_diameter: float = 4.2,
) -> m3d.Manifold:
    """
    Roller-chain sprocket for pitch=8.0mm printable link chain.
    Pitch radius: r_p = pitch / (2 * sin(pi / teeth)).
    """
    rp = pitch / (2.0 * math.sin(math.pi / teeth))
    ra = rp + 0.35 * roller_dia
    # Start with outer disc and subtract seated roller pockets around pitch circle
    disc = m3d.Manifold.cylinder(thickness, ra, ra, max(48, teeth * 6))
    pocket_r = 0.5 * roller_dia + 0.20  # FDM clearance
    for k in range(teeth):
        ang = 2.0 * math.pi * k / teeth
        px = rp * math.cos(ang)
        py = rp * math.sin(ang)
        pocket = m3d.Manifold.cylinder(thickness + 2.0, pocket_r, pocket_r, 24).translate([px, py, -1.0])
        disc = disc - pocket

    # Raised hub + bore
    hub_r = max(0.5 * bore_diameter + 3.0, min(rp - 5.5, 9.0))
    hub = m3d.Manifold.cylinder(thickness + 2.0, hub_r, hub_r, 32)
    bore = m3d.Manifold.cylinder(thickness + 4.0, 0.5 * bore_diameter, 0.5 * bore_diameter, 32).translate([0, 0, -1.0])
    return (disc + hub) - bore


def make_chain_link(
    pitch: float = 8.0,
    outer_width: float = 8.6,
    inner_width: float = 5.0,
    pin_dia: float = 3.8,
) -> m3d.Manifold:
    """
    Single snap-together articulated chain link (pitch = 8.0 mm) mating with
    make_sprocket(pitch=8.0, roller_dia=4.2). Print N links flat on bed and snap
    together end-to-end (0.25 mm FDM hinge clearance).
    """
    # Left end (x = 0): solid roller barrel (width = inner_width - 0.3, dia = pin_dia)
    # Right end (x = pitch): twin fork cheeks with pin holes (total width = outer_width)
    cheek_t = 0.5 * (outer_width - inner_width)
    bar_h = 5.2
    # Two side plates spanning x = 0 .. pitch
    plate_l = m3d.Manifold.cube([pitch, cheek_t, bar_h], center=False).translate([0.0, 0.5 * inner_width, 0.0])
    plate_r = m3d.Manifold.cube([pitch, cheek_t, bar_h], center=False).translate([0.0, -0.5 * outer_width, 0.0])
    # Rounded bosses at x = 0 and x = pitch on both cheeks
    boss_r = 0.5 * bar_h
    for x0 in (0.0, pitch):
        for y0 in (0.5 * inner_width, -0.5 * outer_width):
            b = (
                m3d.Manifold.cylinder(cheek_t, boss_r, boss_r, 24)
                .rotate([-90, 0, 0])
                .translate([x0, y0, boss_r])
            )
            plate_l = plate_l + b

    # Integrated roller pin at x = 0 spanning between cheeks
    pin = (
        m3d.Manifold.cylinder(outer_width, 0.5 * pin_dia, 0.5 * pin_dia, 24)
        .rotate([-90, 0, 0])
        .translate([0.0, -0.5 * outer_width, boss_r])
    )
    body = plate_l + plate_r + pin

    # Snap-open C-socket hole at x = pitch (clearance +0.25 mm)
    hole_r = 0.5 * pin_dia + 0.15
    hole = (
        m3d.Manifold.cylinder(outer_width + 2.0, hole_r, hole_r, 24)
        .rotate([-90, 0, 0])
        .translate([pitch, -0.5 * outer_width - 1.0, boss_r])
    )
    # Small snap-entry mouth on +X end of C-socket (opening width = 0.82 * pin_dia)
    mouth_h = 0.80 * pin_dia
    mouth = m3d.Manifold.cube([boss_r + 1.0, outer_width + 2.0, mouth_h], center=False).translate(
        [pitch, -0.5 * outer_width - 1.0, boss_r - 0.5 * mouth_h]
    )
    return body - hole - mouth


def make_timing_pulley(
    teeth: int = 18,
    pitch: float = 3.0,
    belt_width: float = 6.5,
    bore_diameter: float = 4.2,
) -> m3d.Manifold:
    """
    Flanged HTD-3M timing pulley for the throat's disengaged voice machinery
    at (835, 310) (where a slack rubber/TPU belt hangs slipped off the pulley).
    """
    rp = (teeth * pitch) / (2.0 * math.pi)
    flange_r = rp + 2.5
    flange_t = 1.6
    total_h = belt_width + 2.0 * flange_t

    core = m3d.Manifold.cylinder(total_h, rp, rp, max(48, teeth * 4))
    fl_bot = m3d.Manifold.cylinder(flange_t, flange_r, flange_r, 48)
    fl_top = m3d.Manifold.cylinder(flange_t, flange_r, flange_r, 48).translate([0, 0, total_h - flange_t])
    body = core + fl_bot + fl_top

    # Subtract semicircular tooth grooves around belt zone
    groove_r = 0.85
    for k in range(teeth):
        ang = 2.0 * math.pi * k / teeth
        gx = rp * math.cos(ang)
        gy = rp * math.sin(ang)
        g = m3d.Manifold.cylinder(belt_width, groove_r, groove_r, 16).translate([gx, gy, flange_t])
        body = body - g

    bore = m3d.Manifold.cylinder(total_h + 4.0, 0.5 * bore_diameter, 0.5 * bore_diameter, 36).translate([0, 0, -1.0])
    return body - bore


# ---------------------------------------------------------------------------
# 5. Upper-Zone Industrial Spoked Flywheel (W29 Compression Pass)
# ---------------------------------------------------------------------------
def make_flywheel(
    outer_radius: float = 31.0,
    rim_width: float = 6.2,
    thickness: float = 8.0,
    web_thickness: float = 4.5,
    n_spokes: int = 6,
    bore_diameter: float = 4.2,
) -> m3d.Manifold:
    """
    Heavy-rim spoked industrial flywheel for the upper zone (Plane 2, coaxial on M2).
    Raised outer inertia rim + recessed spoke web + 6 tapered spokes + counterweight boss.
    """
    rim_in = outer_radius - rim_width
    hub_r = 0.5 * bore_diameter + 4.8

    # Outer inertia rim (full thickness)
    outer_ring = (
        m3d.Manifold.cylinder(thickness, outer_radius, outer_radius, 72)
        - m3d.Manifold.cylinder(thickness + 2.0, rim_in, rim_in, 72).translate([0, 0, -1.0])
    )
    # Recessed inner disc web (centered in Z)
    z_web = 0.5 * (thickness - web_thickness)
    web = m3d.Manifold.cylinder(web_thickness, rim_in + 0.8, rim_in + 0.8, 64).translate([0, 0, z_web])

    # Cut 6 clean sector windows through the web to leave 6 tapered spokes
    spoke_w = 4.0
    r_in = hub_r + 1.2
    r_out = rim_in - 1.0
    n_arc = 10
    for i in range(n_spokes):
        a_mid = 2.0 * math.pi * i / n_spokes
        a_half = math.pi / n_spokes
        da_in = math.asin(min(0.82, (0.5 * spoke_w) / max(r_in, 1.0)))
        da_out = math.asin(min(0.82, (0.5 * spoke_w) / max(r_out, 1.0)))
        a0_in, a1_in = a_mid - a_half + da_in, a_mid + a_half - da_in
        a0_out, a1_out = a_mid - a_half + da_out, a_mid + a_half - da_out
        if a1_in > a0_in + 0.08 and a1_out > a0_out + 0.08:
            outer_arc = [(r_out * math.cos(a), r_out * math.sin(a)) for a in np.linspace(a0_out, a1_out, n_arc)]
            inner_arc = [(r_in * math.cos(a), r_in * math.sin(a)) for a in np.linspace(a1_in, a0_in, n_arc)]
            win = m3d.Manifold.extrude(m3d.CrossSection([outer_arc + inner_arc]), thickness + 2.0).translate([0, 0, -1.0])
            web = web - win

    # Raised center hub + small asymmetric counterweight boss on rim (visual spin cue)
    hub = m3d.Manifold.cylinder(thickness + 1.5, hub_r, hub_r, 40)
    cw_r = outer_radius - 0.5 * rim_width
    cw_boss = m3d.Manifold.cylinder(thickness + 1.2, 2.8, 2.5, 20).translate([cw_r, 0.0, 0.0])

    body = outer_ring + web + hub + cw_boss
    bore = m3d.Manifold.cylinder(thickness + 4.0, 0.5 * bore_diameter, 0.5 * bore_diameter, 36).translate([0, 0, -1.0])
    return body - bore


# ---------------------------------------------------------------------------
# 6. Inline Capillary Needle Valve (Body + Knurled Stem, W29 Compression Pass)
# ---------------------------------------------------------------------------
def make_needle_valve_body() -> m3d.Manifold:
    """
    Compact industrial inline needle valve body for 4mm silicone capillary branch.
    Print flat on bottom mounting flange (Z=0), support-free.
    """
    # Base mounting plate (34 x 16 x 3.2 mm) with two M3 ear holes
    base = m3d.Manifold.cube([34.0, 16.0, 3.2], center=False).translate([-17.0, -8.0, 0.0])
    # Central square valve block (16 x 14 x 14 mm)
    block = m3d.Manifold.cube([16.0, 14.0, 14.0], center=False).translate([-8.0, -7.0, 2.5])
    # Hexagonal bonnet tower on +Z (across flats ~13mm)
    bonnet = m3d.Manifold.cylinder(7.0, 7.5, 7.5, 6).translate([0.0, 0.0, 15.5])

    # Left & Right 4mm capillary hose barbs along X axis at Z=9.5mm
    barbs = m3d.Manifold.cylinder(1.0, 1.0, 1.0, 8).translate([0, 0, 5.0])  # absorbed inside block
    for sx in (-1.0, 1.0):
        # Smooth shank + 2 barb ribs
        shank = m3d.Manifold.cylinder(11.0, 2.2, 2.2, 24).rotate([0, sx * 90.0, 0]).translate([sx * 7.0, 0.0, 9.5])
        rib1 = m3d.Manifold.cylinder(2.4, 2.9, 2.2, 24).rotate([0, sx * 90.0, 0]).translate([sx * 11.0, 0.0, 9.5])
        rib2 = m3d.Manifold.cylinder(2.4, 2.9, 2.2, 24).rotate([0, sx * 90.0, 0]).translate([sx * 14.5, 0.0, 9.5])
        barbs = barbs + shank + rib1 + rib2

    body = base + block + bonnet + barbs

    # Subtract central stem bore (5.4 mm), flow bore (2.4 mm), and two M3 mounting holes
    stem_bore = m3d.Manifold.cylinder(18.0, 2.7, 2.7, 28).translate([0.0, 0.0, 6.0])
    flow_bore = m3d.Manifold.cylinder(40.0, 1.2, 1.2, 20).rotate([0, 90.0, 0]).translate([-20.0, 0.0, 9.5])
    m3_l = m3d.Manifold.cylinder(6.0, 1.65, 1.65, 20).translate([-13.0, 0.0, -1.0])
    m3_r = m3d.Manifold.cylinder(6.0, 1.65, 1.65, 20).translate([13.0, 0.0, -1.0])
    return body - stem_bore - flow_bore - m3_l - m3_r


def make_needle_valve_stem() -> m3d.Manifold:
    """
    Needle valve tapered stem + knurled micro-wheel / T-bar knob (prints upside-down
    or upright support-free; flat knob bottom at Z=0).
    """
    # Knurled wheel knob at Z=0..5.5 mm (outer radius 9.5 mm)
    knob = m3d.Manifold.cylinder(5.5, 9.5, 9.2, 36)
    # Subtract 12 radial knurl flutes around perimeter
    for i in range(12):
        ang = 2.0 * math.pi * i / 12
        flute = m3d.Manifold.cylinder(6.5, 1.2, 1.2, 12).translate([9.6 * math.cos(ang), 9.6 * math.sin(ang), -0.5])
        knob = knob - flute
    # Cross-bar handle ridge on top of wheel
    tbar = m3d.Manifold.cube([22.0, 4.2, 3.8], center=False).translate([-11.0, -2.1, 0.0])
    # Stem shaft rising from Z=5.0 to Z=19.5 mm + tapered needle tip to Z=23.0 mm
    shaft = m3d.Manifold.cylinder(14.5, 2.45, 2.45, 28).translate([0.0, 0.0, 5.0])
    tip = m3d.Manifold.cylinder(3.6, 2.45, 0.6, 28).translate([0.0, 0.0, 19.3])
    return knob + tbar + shaft + tip


# ---------------------------------------------------------------------------
# 7. Mechanical 3-Digit Tumbling Counter (Frame + Digit Drum + Pawl, W29)
# ---------------------------------------------------------------------------
def make_tumbling_counter_frame() -> m3d.Manifold:
    """
    Open-front industrial 3-wheel mechanical tumbling counter chassis (42 x 26 x 16 mm).
    Holds 3x 10-tooth digit drums on a horizontal M4 axle with M3 board-mounting tabs.
    """
    # Base plate with left/right mounting ears
    base = m3d.Manifold.cube([48.0, 26.0, 3.0], center=False).translate([-24.0, -13.0, 0.0])
    # Left and right end-walls supporting the horizontal drum axle (Z=11.0 mm)
    wall_l = m3d.Manifold.cube([4.0, 24.0, 18.0], center=False).translate([-17.0, -12.0, 2.5])
    wall_r = m3d.Manifold.cube([4.0, 24.0, 18.0], center=False).translate([13.0, -12.0, 2.5])
    # Rear shroud wall + top viewing bezel lip
    back_w = m3d.Manifold.cube([34.0, 3.0, 18.0], center=False).translate([-17.0, 9.0, 2.5])
    top_lip = m3d.Manifold.cube([34.0, 7.0, 2.8], center=False).translate([-17.0, 5.0, 17.7])
    body = base + wall_l + wall_r + back_w + top_lip

    # Horizontal M4 axle bore through both end-walls at Y=-1.0, Z=12.0
    axle_hole = m3d.Manifold.cylinder(42.0, 2.15, 2.15, 28).rotate([0, 90.0, 0]).translate([-21.0, -1.0, 12.0])
    # Two M3 board-mounting holes on ears
    m3_l = m3d.Manifold.cylinder(6.0, 1.65, 1.65, 20).translate([-20.5, 0.0, -1.0])
    m3_r = m3d.Manifold.cylinder(6.0, 1.65, 1.65, 20).translate([20.5, 0.0, -1.0])
    return body - axle_hole - m3_l - m3_r


def make_tumbling_counter_wheel(outer_radius: float = 10.2, width: float = 7.4, bore_diameter: float = 4.3) -> m3d.Manifold:
    """
    10-position mechanical tumbling counter digit drum (3x per counter).
    Includes 10 crisp ratchet teeth on one flange and 10 digit facet notches on the rim.
    """
    # Main digit drum cylinder (Z=0..5.2 mm)
    drum = m3d.Manifold.cylinder(5.2, outer_radius, outer_radius, 10)  # decagonal digit facets!
    # 10-tooth sawtooth ratchet flange on top (Z=5.0..width)
    pts = []
    step = 2.0 * math.pi / 10
    r_in = outer_radius - 2.4
    r_out = outer_radius - 0.3
    for k in range(10):
        a0 = k * step
        pts.append((r_in * math.cos(a0), r_in * math.sin(a0)))
        pts.append((r_out * math.cos(a0 + 0.18 * step), r_out * math.sin(a0 + 0.18 * step)))
        pts.append((r_in * math.cos(a0 + 0.78 * step), r_in * math.sin(a0 + 0.78 * step)))
    ratchet = m3d.Manifold.extrude(m3d.CrossSection([pts]), width - 5.0).translate([0.0, 0.0, 5.0])
    body = drum + ratchet
    bore = m3d.Manifold.cylinder(width + 3.0, 0.5 * bore_diameter, 0.5 * bore_diameter, 32).translate([0.0, 0.0, -1.0])
    return body - bore


def make_tumbling_counter_pawl(length: float = 28.0, thickness: float = 4.5, pivot_bore: float = 3.2) -> m3d.Manifold:
    """
    Indexing pawl arm driven by an adjacent gear eccentric pin to advance the
    tumbling counter by 1 digit per revolution.
    """
    arm_pts = [
        (-4.0, -3.0),
        (length - 2.0, -2.0),
        (length + 2.5, -5.2),  # hooked ratchet tooth tip
        (length + 3.5, -1.0),
        (length - 2.0, 2.5),
        (-4.0, 3.0),
    ]
    arm = m3d.Manifold.extrude(m3d.CrossSection([arm_pts]), thickness)
    boss = m3d.Manifold.cylinder(thickness + 1.5, 4.5, 4.5, 24)
    body = arm + boss
    hole = m3d.Manifold.cylinder(thickness + 4.0, 0.5 * pivot_bore, 0.5 * pivot_bore, 24).translate([0.0, 0.0, -1.0])
    return body - hole


if __name__ == "__main__":
    tests = [
        ("escape_wheel", make_escape_wheel()),
        ("escapement_anchor", make_escapement_anchor()),
        ("cam_lobe", make_cam_lobe()),
        ("cam_follower_arm", make_cam_follower_arm()),
        ("worm_screw", make_worm_screw()),
        ("worm_wheel", make_worm_wheel()),
        ("worm_bracket", make_worm_bracket()),
        ("sprocket_12t", make_sprocket(12)),
        ("chain_link", make_chain_link()),
        ("voice_pulley", make_timing_pulley()),
        ("flywheel", make_flywheel()),
        ("needle_valve_body", make_needle_valve_body()),
        ("needle_valve_stem", make_needle_valve_stem()),
        ("counter_frame", make_tumbling_counter_frame()),
        ("counter_wheel", make_tumbling_counter_wheel()),
        ("counter_pawl", make_tumbling_counter_pawl()),
    ]
    for name, man in tests:
        res = validate_mesh(manifold_to_trimesh(man), name)
        print(f"{name:20s} passed={res['passed']} watertight={res['is_watertight']} extents={res['extents_mm']} vol={res['volume_mm3']}")
