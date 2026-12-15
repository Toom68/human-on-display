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
# 5. Upper-Zone Weighted Spoked Flywheel (W29 Compression Pass)
# ---------------------------------------------------------------------------
def make_flywheel(
    outer_radius: float = 36.0,
    rim_width: float = 7.5,
    rim_thickness: float = 9.0,
    web_thickness: float = 4.5,
    n_spokes: int = 6,
    bore_diameter: float = 4.2,
) -> m3d.Manifold:
    """
    Weighted 6-spoke cast-iron-style flywheel (OD 72 mm) mounted coaxially on
    an upper-zone M2 gear so it rotates steadily near the top frame edge.
    """
    rim_inner_r = outer_radius - rim_width
    hub_r = max(0.5 * bore_diameter + 4.5, 6.8)

    # Heavy outer rim
    rim_out = m3d.Manifold.cylinder(rim_thickness, outer_radius, outer_radius, 72)
    rim_in = m3d.Manifold.cylinder(rim_thickness + 2.0, rim_inner_r, rim_inner_r, 64).translate([0, 0, -1.0])
    rim = rim_out - rim_in

    # Peripheral balance dimples on front face of rim
    dimple_r = outer_radius - 0.5 * rim_width
    for k in range(12):
        ang = 2.0 * math.pi * k / 12.0
        d = m3d.Manifold.cylinder(2.2, 1.5, 1.5, 16).translate([
            dimple_r * math.cos(ang),
            dimple_r * math.sin(ang),
            rim_thickness - 1.6,
        ])
        rim = rim - d

    # Center hub
    hub = m3d.Manifold.cylinder(rim_thickness, hub_r, hub_r, 40)

    # 6 tapered spokes recessed slightly inside rim thickness
    z_spoke = 0.5 * (rim_thickness - web_thickness)
    spoke_len = rim_inner_r - hub_r + 3.0
    body = rim + hub
    for i in range(n_spokes):
        ang_deg = 360.0 * i / n_spokes
        sp = (
            m3d.Manifold.cube([spoke_len, 4.4, web_thickness], center=False)
            .translate([hub_r - 1.5, -2.2, z_spoke])
            .rotate([0, 0, ang_deg])
        )
        body = body + sp

    bore = m3d.Manifold.cylinder(rim_thickness + 4.0, 0.5 * bore_diameter, 0.5 * bore_diameter, 36).translate([0, 0, -1.0])
    return body - bore


# ---------------------------------------------------------------------------
# 6. Inline Capillary Needle Valve (Body + Knurled T-Bar Knob) (W29)
# ---------------------------------------------------------------------------
def make_needle_valve_body(
    body_len: float = 38.0,
    body_w: float = 16.0,
    body_h: float = 16.0,
    barb_od: float = 4.6,
) -> m3d.Manifold:
    """
    Industrial brass-style inline needle valve body for 4 mm silicone capillary
    return branches (lower-center/left manifold zone). Uses a sealed-septum
    full-bore pass-through conduit (flow bore at z=6.0 mm, 4.2 mm solid barrier
    wall, blind upper stem pocket starting at z=11.5 mm) so the positive-
    displacement peristaltic series loop cannot leak around the printed stem or
    be accidentally dead-headed, while the T-bar knob turns freely.
    """
    bore_z = 6.0
    core = m3d.Manifold.cube([body_len, body_w, body_h], center=False).translate(
        [-0.5 * body_len, -0.5 * body_w, 0.0]
    )
    # Mounting flange base with two M3 ear holes
    flange = m3d.Manifold.cube([body_len - 4.0, body_w + 14.0, 3.5], center=False).translate(
        [-0.5 * (body_len - 4.0), -0.5 * (body_w + 14.0), 0.0]
    )
    # Hex bonnet turret rising on +Z (z=15..26 mm)
    turret = m3d.Manifold.cylinder(11.0, 7.5, 7.0, 6).translate([0.0, 0.0, body_h - 1.0])
    # Opposed 4 mm barbed inlet/outlet nipples along +/- X at z=bore_z
    barbs = m3d.Manifold.cylinder(body_len + 20.0, 0.5 * barb_od, 0.5 * barb_od, 24).rotate([0, 90, 0]).translate(
        [-0.5 * (body_len + 20.0), 0.0, bore_z]
    )
    for sx in (-1.0, 1.0):
        for off in (4.0, 8.0):
            ridge = (
                m3d.Manifold.cylinder(2.0, 0.5 * barb_od + 0.7, 0.5 * barb_od, 24)
                .rotate([0, 90 if sx > 0 else -90, 0])
                .translate([sx * (0.5 * body_len + off), 0.0, bore_z])
            )
            barbs = barbs + ridge

    body = core + flange + turret + barbs

    # Sealed full-bore flow conduit (z=4.7..7.3 mm) + isolated blind stem pocket (z=11.5..27 mm)
    flow_bore = m3d.Manifold.cylinder(body_len + 24.0, 1.3, 1.3, 20).rotate([0, 90, 0]).translate(
        [-0.5 * (body_len + 24.0), 0.0, bore_z]
    )
    stem_bore = m3d.Manifold.cylinder(body_h + 4.0, 3.1, 3.1, 24).translate([0.0, 0.0, 11.5])
    body = body - flow_bore - stem_bore
    for sy in (-1.0, 1.0):
        mh = m3d.Manifold.cylinder(6.0, 1.65, 1.65, 18).translate([0.0, sy * (0.5 * body_w + 3.8), -1.0])
        body = body - mh
    return body


def make_needle_valve_knob(
    stem_h: float = 14.0,
    stem_r: float = 2.9,
    bar_len: float = 26.0,
) -> m3d.Manifold:
    """Knurled T-bar / cross needle-valve knob seating in the sealed blind turret of make_needle_valve_body."""
    stem = m3d.Manifold.cylinder(stem_h, stem_r, stem_r, 24)
    collar = m3d.Manifold.cylinder(5.5, 6.2, 6.2, 16).translate([0.0, 0.0, stem_h - 1.5])
    tbar = m3d.Manifold.cylinder(bar_len, 2.6, 2.6, 20).rotate([0, 90, 0]).translate(
        [-0.5 * bar_len, 0.0, stem_h + 1.4]
    )
    end_l = m3d.Manifold.sphere(3.3, 16).translate([-0.5 * bar_len, 0.0, stem_h + 1.4])
    end_r = m3d.Manifold.sphere(3.3, 16).translate([0.5 * bar_len, 0.0, stem_h + 1.4])
    return stem + collar + tbar + end_l + end_r


# ---------------------------------------------------------------------------
# 7. Mechanical 3-Wheel Tumbling Counter (Frame + Drum Wheel) (W29)
# ---------------------------------------------------------------------------
def make_tumbling_counter_frame(
    n_wheels: int = 3,
    wheel_w: float = 10.5,
    wheel_r: float = 11.5,
) -> m3d.Manifold:
    """
    Open-window C-frame housing for a 3-digit mechanical tumbling counter
    (52 x 28 x 24 mm). Mounts flat on board/plate with two M3 flange holes.
    """
    inner_w = n_wheels * wheel_w + 3.0
    wall_t = 4.0
    total_w = inner_w + 2.0 * wall_t
    depth = 2.0 * wheel_r + 5.0
    height = 2.0 * wheel_r + 2.0

    base = m3d.Manifold.cube([total_w + 12.0, depth, 3.2], center=False).translate(
        [-0.5 * (total_w + 12.0), -0.5 * depth, 0.0]
    )
    cheek_l = m3d.Manifold.cube([wall_t, depth, height], center=False).translate(
        [-0.5 * total_w, -0.5 * depth, 0.0]
    )
    cheek_r = m3d.Manifold.cube([wall_t, depth, height], center=False).translate(
        [0.5 * total_w - wall_t, -0.5 * depth, 0.0]
    )
    # Partial top bridge with reading window cutout
    top_bridge = m3d.Manifold.cube([total_w, 6.0, 3.0], center=False).translate(
        [-0.5 * total_w, -0.5 * depth, height - 3.0]
    )
    body = base + cheek_l + cheek_r + top_bridge

    # Horizontal axle bore (4.2 mm) through both cheeks
    axle_z = 3.2 + wheel_r + 0.5
    axle = m3d.Manifold.cylinder(total_w + 4.0, 2.1, 2.1, 24).rotate([0, 90, 0]).translate(
        [-0.5 * total_w - 2.0, 0.0, axle_z]
    )
    body = body - axle

    # Two M3 mounting ear holes
    for sx in (-1.0, 1.0):
        mh = m3d.Manifold.cylinder(6.0, 1.65, 1.65, 18).translate([sx * (0.5 * total_w + 3.2), 0.0, -1.0])
        body = body - mh
    return body


def make_tumbling_counter_wheel(
    outer_r: float = 11.0,
    width: float = 9.5,
    bore_diameter: float = 4.3,
) -> m3d.Manifold:
    """
    Single 10-position notched odometer drum wheel (print 3x) with 10 ratchet
    index grooves around the perimeter and a carry-lug boss on one side.
    """
    drum = m3d.Manifold.cylinder(width, outer_r, outer_r, 40)
    # 10 index notches around the drum perimeter (gives crisp 10-facet read)
    for k in range(10):
        ang = 2.0 * math.pi * k / 10.0
        notch = (
            m3d.Manifold.cube([2.2, 1.3, width + 1.0], center=False)
            .translate([outer_r - 1.1, -0.65, -0.5])
            .rotate([0, 0, math.degrees(ang)])
        )
        drum = drum - notch
    # Side carry lug
    lug = m3d.Manifold.cylinder(1.5, 1.6, 1.6, 16).translate([outer_r - 3.2, 0.0, width - 0.2])
    drum = drum + lug
    bore = m3d.Manifold.cylinder(width + 4.0, 0.5 * bore_diameter, 0.5 * bore_diameter, 28).translate([0, 0, -1.0])
    return drum - bore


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
        ("needle_valve_knob", make_needle_valve_knob()),
        ("counter_frame", make_tumbling_counter_frame()),
        ("counter_wheel", make_tumbling_counter_wheel()),
    ]
    for name, man in tests:
        res = validate_mesh(manifold_to_trimesh(man), name)
        print(f"{name:20s} passed={res['passed']} watertight={res['is_watertight']} extents={res['extents_mm']} vol={res['volume_mm3']}")
