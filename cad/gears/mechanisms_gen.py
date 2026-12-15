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
# 5. W29 Compression Pass Mechanisms: Spoked Flywheel, Needle Valve, Tumbling Counter
# ---------------------------------------------------------------------------
def make_spoked_flywheel(
    outer_radius: float = 38.0,
    rim_width: float = 10.5,
    thickness: float = 9.0,
    n_spokes: int = 5,
    bore_diameter: float = 4.2,
) -> m3d.Manifold:
    """
    Heavy spoked industrial flywheel (Ø76 mm OD) for the upper-center zone,
    mounted coaxially on Train M2 (Plane 2). Thick weighted rim with 5 tapered
    spokes, machined balance dimples, and raised central boss.
    """
    inner_r = outer_radius - rim_width
    hub_r = max(0.5 * bore_diameter + 5.5, 9.5)

    # Heavy outer rim
    rim = m3d.Manifold.cylinder(thickness, outer_radius, outer_radius, 72) - (
        m3d.Manifold.cylinder(thickness + 2.0, inner_r, inner_r, 64).translate([0, 0, -1.0])
    )
    # 5 balance holes through rim for industrial machined detail
    mid_rim_r = 0.5 * (outer_radius + inner_r)
    for k in range(n_spokes):
        ang = 2.0 * math.pi * (k + 0.5) / n_spokes
        bh = m3d.Manifold.cylinder(thickness + 2.0, 2.2, 2.2, 20).translate(
            [mid_rim_r * math.cos(ang), mid_rim_r * math.sin(ang), -1.0]
        )
        rim = rim - bh

    # 5 tapered spokes (slightly recessed in Z for depth)
    spoke_t = thickness - 3.2
    spoke_z0 = 1.6
    spoke_len = inner_r - hub_r + 3.0
    body = rim
    for k in range(n_spokes):
        ang_deg = 360.0 * k / n_spokes
        s_pts = [
            (hub_r - 1.5, -3.2),
            (inner_r + 1.5, -2.2),
            (inner_r + 1.5, 2.2),
            (hub_r - 1.5, 3.2),
        ]
        sp = m3d.Manifold.extrude(m3d.CrossSection([s_pts]), spoke_t).translate([0, 0, spoke_z0]).rotate([0, 0, ang_deg])
        body = body + sp

    # Raised central hub + M4 bore
    hub = m3d.Manifold.cylinder(thickness + 2.0, hub_r, hub_r, 36)
    bore = m3d.Manifold.cylinder(thickness + 4.0, 0.5 * bore_diameter, 0.5 * bore_diameter, 36).translate([0, 0, -1.0])
    return (body + hub) - bore


def make_needle_valve_body(
    body_len: float = 24.0,
    barb_len: float = 11.0,
    barb_od: float = 5.2,
    height_z: float = 20.0,
) -> m3d.Manifold:
    """
    Inline industrial needle valve body for 4mm silicone capillary tubing.
    Opposing ribbed hose barbs along X, hex-profile valve block, vertical
    gland bonnet with Ø5.2 mm stem bore, and M3 mounting flange.
    """
    # Mounting flange base (4mm thick) with M3 ears in Y
    flange = m3d.Manifold.cube([body_len, 30.0, 3.5], center=False).translate([-0.5 * body_len, -15.0, 0.0])
    # Main hex-like valve block
    block = m3d.Manifold.cube([body_len, 16.0, 14.0], center=False).translate([-0.5 * body_len, -8.0, 2.0])
    # Vertical bonnet tower
    bonnet = m3d.Manifold.cylinder(height_z, 6.8, 6.2, 6).translate([0.0, 0.0, 2.0])
    body = flange + block + bonnet

    # Opposing 4mm silicone hose barbs on -X and +X
    for sgn in (-1.0, 1.0):
        bx0 = sgn * (0.5 * body_len - 1.0)
        shaft = (
            m3d.Manifold.cylinder(barb_len, 2.1, 2.1, 24)
            .rotate([0, 90 if sgn > 0 else -90, 0])
            .translate([bx0, 0.0, 9.0])
        )
        body = body + shaft
        for r_idx, frac in enumerate((0.35, 0.72)):
            rx = bx0 + sgn * barb_len * frac
            rib = (
                m3d.Manifold.cylinder(2.6, 0.5 * barb_od, 2.0, 24)
                .rotate([0, 90 if sgn > 0 else -90, 0])
                .translate([rx, 0.0, 9.0])
            )
            body = body + rib

    # Subtract internal fluid passage + vertical stem bore + 2x M3 mounting holes
    fluid_bore = (
        m3d.Manifold.cylinder(body_len + 2.0 * barb_len + 4.0, 1.25, 1.25, 20)
        .rotate([0, 90, 0])
        .translate([-(0.5 * body_len + barb_len + 2.0), 0.0, 9.0])
    )
    stem_bore = m3d.Manifold.cylinder(height_z + 2.0, 2.6, 2.6, 24).translate([0.0, 0.0, 7.5])
    body = body - fluid_bore - stem_bore
    for sy in (-11.5, 11.5):
        mh = m3d.Manifold.cylinder(6.0, 1.65, 1.65, 20).translate([0.0, sy, -1.0])
        body = body - mh
    return body


def make_needle_valve_knob(
    knob_radius: float = 10.5,
    knob_h: float = 9.0,
    stem_dia: float = 4.8,
    stem_h: float = 12.0,
) -> m3d.Manifold:
    """
    Fluted/knurled industrial needle valve adjustment knob + cross-bar handle.
    Mates into make_needle_valve_body() vertical bonnet.
    """
    stem = m3d.Manifold.cylinder(stem_h, 0.5 * stem_dia, 0.5 * stem_dia, 28)
    head = m3d.Manifold.cylinder(knob_h, knob_radius, knob_radius, 36).translate([0, 0, stem_h])
    # Cross-bar T-handle on top for clinical micro-adjustment look
    tbar = (
        m3d.Manifold.cylinder(28.0, 2.4, 2.4, 20)
        .rotate([0, 90, 0])
        .translate([-14.0, 0.0, stem_h + knob_h - 2.4])
    )
    body = stem + head + tbar
    # 12 perimeter knurl flutes
    for k in range(12):
        ang = 2.0 * math.pi * k / 12.0
        flute = m3d.Manifold.cylinder(knob_h + 1.0, 1.35, 1.35, 12).translate(
            [(knob_radius + 0.3) * math.cos(ang), (knob_radius + 0.3) * math.sin(ang), stem_h - 0.5]
        )
        body = body - flute
    return body


def make_tumbling_counter_frame(
    n_drums: int = 3,
    drum_width: float = 13.5,
    drum_radius: float = 11.0,
) -> m3d.Manifold:
    """
    3-drum mechanical tumbling counter housing (odometer-style cycle counter).
    Open-windowed industrial steel-look bezel with 3 viewing slots, M3 mounting
    ears, and horizontal Ø4.2 mm axle bores.
    """
    wall = 4.0
    gap = 1.2
    inner_x = n_drums * drum_width + (n_drums + 1) * gap
    outer_x = inner_x + 2.0 * wall
    outer_y = 2.0 * (drum_radius + 3.5)
    height_z = 2.0 * drum_radius + 5.0

    # Solid outer shell
    shell = m3d.Manifold.cube([outer_x, outer_y, height_z], center=False).translate(
        [-0.5 * outer_x, -0.5 * outer_y, 0.0]
    )
    # Mounting ears left & right
    ears = m3d.Manifold.cube([outer_x + 14.0, 14.0, 3.8], center=False).translate(
        [-0.5 * (outer_x + 14.0), -7.0, 0.0]
    )
    body = shell + ears

    # Hollow inner cavity for the 3 drums (open bottom/back slightly for assembly)
    cav = m3d.Manifold.cube([inner_x, outer_y - 6.0, height_z - 3.5], center=False).translate(
        [-0.5 * inner_x, -0.5 * (outer_y - 6.0), -0.5]
    )
    body = body - cav

    # 3 rectangular digit viewing windows on front (+Z) face
    for i in range(n_drums):
        wx = -0.5 * inner_x + gap + i * (drum_width + gap) + 1.5
        win = m3d.Manifold.cube([drum_width - 3.0, 11.0, 6.0], center=False).translate(
            [wx, -5.5, height_z - 4.5]
        )
        body = body - win

    # Horizontal axle bore along X
    axle = (
        m3d.Manifold.cylinder(outer_x + 4.0, 2.15, 2.15, 24)
        .rotate([0, 90, 0])
        .translate([-0.5 * outer_x - 2.0, 0.0, drum_radius + 1.5])
    )
    body = body - axle

    # 2x M3 mounting holes in ears
    for sx in (-0.5 * outer_x - 3.8, 0.5 * outer_x + 3.8):
        mh = m3d.Manifold.cylinder(6.0, 1.65, 1.65, 20).translate([sx, 0.0, -1.0])
        body = body - mh

    return body


def make_tumbling_counter_drum(
    outer_radius: float = 10.6,
    width: float = 13.0,
    bore_diameter: float = 4.2,
    n_digits: int = 10,
) -> m3d.Manifold:
    """
    Single cylindrical digit drum for the 3-drum mechanical tumbling counter.
    Main numbered barrel (z=0..width-2.4) with 10 radial digit divider grooves,
    plus an exposed 10-tooth ratchet wheel on the +Z cheek (z=width-2.4..width)
    for pawl/finger indexing. Print standing flat on Z.
    """
    barrel_w = width - 2.4
    cyl = m3d.Manifold.cylinder(barrel_w, outer_radius, outer_radius, 60)
    # 10 tactile digit divider grooves around barrel perimeter
    for k in range(n_digits):
        ang = 2.0 * math.pi * k / n_digits
        gx = (outer_radius + 0.15) * math.cos(ang)
        gy = (outer_radius + 0.15) * math.sin(ang)
        groove = m3d.Manifold.cylinder(barrel_w - 2.0, 0.85, 0.85, 12).translate([gx, gy, 1.0])
        cyl = cyl - groove

    # Exposed 10-tooth ratchet wheel on +Z cheek (r_root=7.2 .. r_tip=9.8 mm)
    r_root = outer_radius - 3.4
    r_tip = outer_radius - 0.8
    pts = []
    for k in range(n_digits):
        a0 = 2.0 * math.pi * k / n_digits
        a_tip = a0 + 2.0 * math.pi * 0.72 / n_digits
        a_drop = a0 + 2.0 * math.pi * 0.85 / n_digits
        pts.append([r_root * math.cos(a0), r_root * math.sin(a0)])
        pts.append([r_tip * math.cos(a_tip), r_tip * math.sin(a_tip)])
        pts.append([r_root * math.cos(a_drop), r_root * math.sin(a_drop)])
    ratchet = m3d.Manifold.extrude(m3d.CrossSection([pts]), 2.4).translate([0, 0, barrel_w])
    # Overlap slightly into barrel for clean manifold union
    ratchet_join = m3d.Manifold.cylinder(0.6, r_root, r_root, 32).translate([0, 0, barrel_w - 0.4])

    bore = m3d.Manifold.cylinder(width + 4.0, 0.5 * bore_diameter, 0.5 * bore_diameter, 32).translate([0, 0, -1.0])
    return (cyl + ratchet + ratchet_join) - bore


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
        ("spoked_flywheel", make_spoked_flywheel()),
        ("needle_valve_body", make_needle_valve_body()),
        ("needle_valve_knob", make_needle_valve_knob()),
        ("counter_frame", make_tumbling_counter_frame()),
        ("counter_drum", make_tumbling_counter_drum()),
    ]
    for name, man in tests:
        res = validate_mesh(manifold_to_trimesh(man), name)
        print(f"{name:20s} passed={res['passed']} watertight={res['is_watertight']} extents={res['extents_mm']} vol={res['volume_mm3']}")
